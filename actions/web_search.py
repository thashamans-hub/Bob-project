from __future__ import annotations

import json
import os
import time
import traceback
from datetime import datetime
from typing import Any

_WEB_SEARCH_CACHE: dict[tuple[str, str], tuple[float, str]] = {}
_WEB_SEARCH_TTL_S = 300.0


class SearchOutcome:
    """Compatibility container for search results."""

    def __init__(self, status: str, data: Any = None, error: str | None = None, origin: str | None = None, **kwargs):
        self.status = status
        self.data = data
        self.error = error
        self.origin = origin
        self.meta = kwargs

    def __str__(self) -> str:
        if isinstance(self.data, str):
            return self.data
        if self.error:
            return self.error
        try:
            return json.dumps(self.data, ensure_ascii=False)
        except Exception:
            return str(self.data)

    @staticmethod
    def success(result_data: Any):
        return SearchOutcome(status="success", data=result_data)

    @staticmethod
    def failed(operation: str, message: str, **kwargs):
        return SearchOutcome(status="failed", error=message, **kwargs)

    @staticmethod
    def untrusted(origin: str, result: Any):
        return SearchOutcome(status="success", data=result, origin=origin)


def _get_api_key() -> str | None:
    try:
        from memory.config_manager import get_gemini_key
        key = get_gemini_key()
        if key:
            return str(key).strip()
    except Exception:
        pass
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        val = os.getenv(name)
        if val:
            return val.strip()
    return None


def _normalize(args, kwargs) -> dict:
    if args and isinstance(args[0], dict):
        p = dict(args[0])
    else:
        p = {}
    p.update(kwargs)
    # allow web_search("query") style
    if args and isinstance(args[0], str):
        p.setdefault("query", args[0])
    # allow web_search(query="...") already in kwargs
    return p


def _run_grounded_search(query: str, mode: str) -> str:
    api_key = _get_api_key()
    if not api_key:
        return "Search failed: Gemini API key not configured."

    try:
        from google import genai
        from google.genai import types as gtypes
    except Exception as e:
        return f"Search failed: google-genai unavailable ({e})."

    prompt = query.strip()
    if mode == "news":
        prompt = (
            "Find the latest top world news headlines today. "
            "Return 5 short bullet headlines with source names. "
            f"Topic/query: {query}"
        )
    elif mode == "price":
        prompt = f"Find current price information and sources for: {query}"
    elif mode == "research":
        prompt = f"Research and summarize with key facts and sources: {query}"

    try:
        client = genai.Client(api_key=api_key)
        cfg = gtypes.GenerateContentConfig(
            tools=[gtypes.Tool(google_search=gtypes.GoogleSearch())],
            temperature=0.2,
        )
        last_err = None
        resp = None
        for model in ("gemini-3.5-flash", "gemini-3.8-flash", "gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-3.1-flash-lite"):
            try:
                resp = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=cfg,
                )
                last_err = None
                break
            except Exception as e:
                last_err = e
                msg = str(e)
                if "404" in msg or "NOT_FOUND" in msg or "no longer available" in msg.lower():
                    continue
                # for quota/transient, also try next
                continue
        if last_err and resp is None:
            # Fallback: plain generation (no grounding) - less current but better than nothing
            try:
                plain_cfg = gtypes.GenerateContentConfig(temperature=0.2)
                for model in ("gemini-3.5-flash", "gemini-3.8-flash", "gemini-2.5-flash-lite", "gemini-3.1-flash-lite"):
                    try:
                        resp = client.models.generate_content(
                            model=model,
                            contents=prompt + "\nIf you lack live browsing, give best-effort recent known headlines and clearly say they may be outdated.",
                            config=plain_cfg,
                        )
                        last_err = None
                        break
                    except Exception as e:
                        last_err = e
                        continue
            except Exception:
                pass
        if last_err and resp is None:
            raise last_err
        text = (getattr(resp, "text", None) or "").strip()
        if not text:
            # try candidates
            try:
                cands = getattr(resp, "candidates", None) or []
                if cands:
                    parts = cands[0].content.parts or []
                    text = "\n".join(getattr(p, "text", "") for p in parts if getattr(p, "text", "")).strip()
            except Exception:
                pass
        if not text:
            return "No news found." if mode == "news" else "Search failed: empty response."
        return text
    except Exception as e:
        msg = str(e)
        if any(x in msg for x in ["429", "Too Many Requests", "503", "UNAVAILABLE", "404", "NOT_FOUND"]):
            return f"Search unavailable right now (API limit/model issue). {msg[:180]}"
        return f"Search failed: {e}"


def web_search(*args, **kwargs) -> str:
    params = _normalize(args, kwargs)
    query = str(params.get("query") or params.get("q") or "").strip()
    mode = str(params.get("mode") or "search").strip().lower()
    items = params.get("items") or []
    aspect = str(params.get("aspect") or "").strip()

    if not query and items:
        query = " vs ".join([str(x) for x in items if str(x).strip()])
    if not query:
        return "Search failed: missing query."

    if mode == "compare" and items:
        query = f"Compare {', '.join(str(i) for i in items)}. Aspect: {aspect or 'general'}. {query}"

    cache_key = (mode, query.strip().lower())
    now = time.time()
    try:
        hit = _WEB_SEARCH_CACHE.get(cache_key)
        if hit and (now - hit[0]) <= _WEB_SEARCH_TTL_S:
            return hit[1]
    except Exception:
        pass

    result = _run_grounded_search(query, mode)
    try:
        if isinstance(result, str) and result and not result.startswith(("Search failed", "No news found.")):
            _WEB_SEARCH_CACHE[cache_key] = (now, result)
            if len(_WEB_SEARCH_CACHE) > 64:
                # drop oldest
                for k in sorted(_WEB_SEARCH_CACHE.keys(), key=lambda kk: _WEB_SEARCH_CACHE[kk][0])[:16]:
                    _WEB_SEARCH_CACHE.pop(k, None)
    except Exception:
        pass
    return result


TOOL = {
    "name": "web_search",
    "description": (
        "Search the web for current information, news, prices, or research using Gemini grounding. "
        "Modes: search, news, research, price, compare. Returns a text summary."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "query": {"type": "STRING", "description": "Search query or topic"},
            "mode": {"type": "STRING", "description": "search | news | research | price | compare"},
            "items": {"type": "ARRAY", "items": {"type": "STRING"}, "description": "Items to compare (compare mode)"},
            "aspect": {"type": "STRING", "description": "Comparison aspect: price | specs | reviews | features"}
        },
        "required": ["query"]
    },
    "handler": web_search,
}
