"""
One place where the assistant's one-shot Gemini calls are made.

WHY THIS EXISTS
    The live conversation runs on the Live API and is not what this file is
    about. Everything else — reading a screenshot, parsing a flight page,
    turning a request into a shell command, working out which WhatsApp button
    answers a call — was a separate `genai.Client(...)` built at the point of
    use, with the model name written inline. Sixteen files did it, twenty-six
    times, and not one of them set a timeout.

    That is not tidiness, it is three real faults:

    NO TIMEOUT.  The SDK waits forever by default. `gemini-flash-latest` spent
    an afternoon returning 504 DEADLINE_EXCEEDED, and every one of those calls
    became an unbounded hang — measured at ten seconds of silence while a phone
    rang, and worse elsewhere, because nothing was there to give up.

    NO FALLBACK.  One hardcoded alias meant that when that alias was unwell,
    the feature was simply gone. A ladder costs nothing when the first rung
    works and saves the feature when it does not.

    NO SINGLE PLACE TO CHANGE.  A new model release meant editing sixteen files
    and hoping none were missed.

THE LIVE MODEL DOES THIS WORK, AND IT LEADS THE LADDER
    Not the user's conversation — a separate, throwaway session per call, so
    nothing a plugin asks is ever heard by the person at the microphone.

    It leads because of quota. This is a voice assistant; the Live API is the
    dependency it already has, and it draws on a different pool from the text
    models. On the free tier it is the TEXT pool that runs out, and when it does
    every side call fails and the feature behind it dies with it. Putting Live
    first means ordinary use stops spending the pool that runs dry.

    The reply arrives through output_transcription, because these models refuse
    response_modalities=["TEXT"] with a 1007 — they only speak. That sounds
    fatal for structured output and is not: the transcription is the model's own
    text of what it said, and it returned "Mum ❤ click here for contact info",
    indented Python inside markdown fences, and src/utils/helpers_v2.py
    character for character.

    It cannot carry grounding metadata, so grounded web search stays on REST.

THE LADDER, MEASURED
    Live, one throwaway session:
        connect                     0.24s
        short structured JSON       1.7 - 2.8s
        2300 characters of code     3.39s, not truncated
        three concurrent sessions   all fine, 4.77s wall clock
    REST text models, same prompt, same afternoon:
        gemini-2.5-flash-lite       0.76s   ...then 429, quota exhausted
        gemini-2.5-flash            0.80s   ...then 429
        gemini-flash-lite-latest    2.58s
        gemini-flash-latest         504, every time
    So REST is two to four times quicker while it lasts, and the whole point of
    the ladder is that it does not last. Pinned REST names sit behind Live;
    rolling `-latest` aliases sit behind those, because they were the ones
    having a bad day.

    Where the answer depends only on stable input, cache it and neither pool is
    touched twice: `plugins/_whatsapp_core.py` is the worked example — one
    request per WhatsApp language for the lifetime of the install.
"""
from __future__ import annotations

import asyncio
import json
import re
import sys
import time
import threading
from pathlib import Path
from typing import Optional

if getattr(sys, "frozen", False):
    _BASE = Path(sys.executable).parent
else:
    _BASE = Path(__file__).resolve().parent.parent

_KEY_FILE = _BASE / "config" / "api_keys.json"

# Ladders, tried left to right. Change a model HERE and the whole app follows.
FAST = "fast"      # short classification, extraction, one-line decisions
SMART = "smart"    # reasoning, generation, long documents, images
SEARCH = "search"  # grounded search — REST only, see below

# A rung that means "ask the Live model instead", through a short throwaway
# session rather than the REST text API.
LIVE = "live"

# A rung that means "ask a provider from providers/ instead" — a local model, or
# another vendor's API. The id after the prefix is whatever the settings panel
# stored, so the cooldown machinery below treats it exactly like a model name
# and rests it on quota, absence or silence without knowing what it is.
PROVIDER_PREFIX = "prov:"

# Every model this key can reach, in the order to try them. A rung that runs
# out of quota is skipped for a while and the next one answers.
_LADDERS = {
    FAST: (LIVE,
           "gemini-2.5-flash-lite", "gemini-3.5-flash-lite",
           "gemini-3.1-flash-lite", "gemini-flash-lite-latest",
           "gemini-2.5-flash", "gemini-3.5-flash",
           "gemini-3.6-flash", "gemini-3-flash-preview"),
    SMART: (LIVE,
            "gemini-2.5-flash", "gemini-3.5-flash",
            "gemini-2.5-flash-lite", "gemini-3.5-flash-lite",
            "gemini-3.1-flash-lite",
            "gemini-3.6-flash", "gemini-3-flash-preview"),
    SEARCH: ("gemini-2.5-flash", "gemini-3.5-flash", "gemini-2.5-flash-lite",
             "gemini-3.1-flash-lite"),
}

LIVE_MODELS = (
    "models/gemini-3.1-flash-live-preview",
    "models/gemini-2.5-flash-native-audio-preview-12-2025",
)

_LIVE_FALLBACK = "models/gemini-3.1-flash-live-preview"

_LIVE_SLOTS = threading.BoundedSemaphore(3)
_LIVE_SLOT_WAIT = 3.0

_ONE_SHOT_SYSTEM = (
    "You are a data-processing function, not an assistant and not in a "
    "conversation. There is no person listening to you. Produce exactly the "
    "output the request asks for and nothing else: no greeting, no "
    "acknowledgement, no 'Understood', no explanation, no closing remark, no "
    "restating of the question. If the request asks for JSON, emit only the "
    "JSON. If it asks for code, emit only the code. If it asks for one word, "
    "emit that one word. Preserve the exact spelling, punctuation, capitals "
    "and whitespace of anything you are asked to copy or return."
)

DEFAULT_TIMEOUT_MS = 10_000
MIN_TIMEOUT_MS = 10_000

_key_lock = threading.Lock()
_cached_key: str | None = None

_COOLDOWN_SECONDS = 300
_GONE_SECONDS = 6 * 60 * 60
_UNAVAILABLE_SECONDS = 30 * 60
_cooldown: dict[str, float] = {}
_cool_lock = threading.Lock()


def _cool(model: str, seconds: float = _COOLDOWN_SECONDS) -> None:
    with _cool_lock:
        _cooldown[model] = time.monotonic() + seconds


def is_quota_error(err: str) -> bool:
    return "429" in err or "RESOURCE_EXHAUSTED" in err


def is_unavailable_error(err: str) -> bool:
    low = err.lower()
    return ("503" in err or "504" in err
            or "unavailable" in low or "deadline_exceeded" in low)


def is_gone_error(err: str) -> bool:
    low = err.lower()
    return ("404" in err or "not found" in low or "is not supported" in low
            or "permission" in low or "403" in err)


def live_model() -> str:
    for m in LIVE_MODELS:
        if not _cooling(m):
            return m
    return LIVE_MODELS[0]


def note_live_failure(model: str, err: str) -> bool:
    if is_quota_error(err):
        _cool(model, _COOLDOWN_SECONDS)
        print(f"[Gemini] Live model {model} is out of quota — "
              f"switching for {_COOLDOWN_SECONDS // 60} minutes.")
        return True
    if is_gone_error(err):
        _cool(model, _GONE_SECONDS)
        print(f"[Gemini] Live model {model} is unavailable to this key — "
              f"setting it aside.")
        return True
    return False


def _cooling(model: str) -> bool:
    with _cool_lock:
        until = _cooldown.get(model, 0.0)
        if until and time.monotonic() < until:
            return True
        _cooldown.pop(model, None)
        return False


def api_key(refresh: bool = False) -> str:
    global _cached_key
    with _key_lock:
        if _cached_key is not None and not refresh:
            return _cached_key
        try:
            data = json.loads(_KEY_FILE.read_text(encoding="utf-8"))
            _cached_key = str(data.get("gemini_api_key") or "")
        except Exception:
            _cached_key = ""
        return _cached_key


def client(timeout_ms: int = DEFAULT_TIMEOUT_MS, key: str = ""):
    from google import genai
    from google.genai import types as gtypes

    key = key or api_key()
    if not key:
        raise RuntimeError("no Gemini API key is configured")
    return genai.Client(
        api_key=key,
        http_options=gtypes.HttpOptions(timeout=max(MIN_TIMEOUT_MS, int(timeout_ms))),
    )


class _Reply:
    __slots__ = ("text",)

    def __init__(self, text: str):
        self.text = text


def _live_model() -> str:
    return getattr(sys.modules.get("main"), "LIVE_MODEL", None) or _LIVE_FALLBACK


def _to_live_parts(contents) -> list:
    import base64

    items = contents if isinstance(contents, (list, tuple)) else [contents]
    parts = []
    for item in items:
        if isinstance(item, str):
            parts.append({"text": item})
            continue
        blob = getattr(item, "inline_data", None)
        if blob is not None:
            data = getattr(blob, "data", None)
            mime = getattr(blob, "mime_type", None) or "application/octet-stream"
            if isinstance(data, bytes):
                data = base64.b64encode(data).decode("ascii")
            parts.append({"inline_data": {"mime_type": mime, "data": data}})
            continue
        txt = getattr(item, "text", None)
        if txt:
            parts.append({"text": txt})
            continue
        if isinstance(item, dict):
            parts.append(item)
    return parts


def _carries_recording(contents) -> bool:
    if isinstance(contents, str):
        return False
    items = contents if isinstance(contents, (list, tuple)) else [contents]
    for item in items:
        if isinstance(item, str):
            continue
        mime = None
        blob = getattr(item, "inline_data", None)
        if blob is not None:
            mime = getattr(blob, "mime_type", None)
        elif isinstance(item, dict):
            inline = item.get("inline_data") or item.get("inlineData")
            if isinstance(inline, dict):
                mime = inline.get("mime_type") or inline.get("mimeType")
        if isinstance(mime, str) and mime.startswith(("audio/", "video/")):
            return True
    return False


async def _live_turn(parts: list, system: str, key: str, timeout_s: float) -> str:
    from google import genai
    from google.genai import types as gtypes

    cl = genai.Client(api_key=key, http_options={"api_version": "v1beta"})
    kwargs = {
        "response_modalities": ["AUDIO"],
        "output_audio_transcription": {},
        "system_instruction": _ONE_SHOT_SYSTEM + (f"\n\n{system}" if system else ""),
    }

    cm = cl.aio.live.connect(model=_live_model(),
                             config=gtypes.LiveConnectConfig(**kwargs))
    session = await asyncio.wait_for(cm.__aenter__(), 30)
    try:
        await session.send_client_content(
            turns={"role": "user", "parts": parts}, turn_complete=True)
        chunks: list[str] = []

        async def drain():
            async for resp in session.receive():
                sc = getattr(resp, "server_content", None)
                if sc and sc.output_transcription and sc.output_transcription.text:
                    chunks.append(sc.output_transcription.text)

        await asyncio.wait_for(drain(), timeout=timeout_s)
        try:
            await asyncio.wait_for(drain(), timeout=1.5)
        except asyncio.TimeoutError:
            pass
        return "".join(chunks).strip()
    finally:
        try:
            await cm.__aexit__(None, None, None)
        except Exception:
            pass


def _live_call(contents, config, timeout_ms: int, key: str):
    system = ""
    if config is not None:
        system = getattr(config, "system_instruction", None) or \
            (config.get("system_instruction") if isinstance(config, dict) else "") or ""

    parts = _to_live_parts(contents)
    if not parts:
        return None

    if not _LIVE_SLOTS.acquire(timeout=_LIVE_SLOT_WAIT):
        raise RuntimeError("no free Live slot — leaving them for the conversation")

    box: dict = {}

    def runner():
        try:
            box["text"] = asyncio.run(
                _live_turn(parts, str(system), key, max(10.0, timeout_ms / 1000.0)))
        except BaseException as e:
            box["error"] = e

    try:
        th = threading.Thread(target=runner, daemon=True, name="gemini-live-oneshot")
        th.start()
        th.join(timeout=max(15.0, timeout_ms / 1000.0 + 20.0))
    finally:
        _LIVE_SLOTS.release()
    if "error" in box:
        raise box["error"]
    text = box.get("text")
    return _Reply(text) if text else None


# ─────────────────────────────────────────────────────────────────────────────
#  The provider rung
# ─────────────────────────────────────────────────────────────────────────────
_prov_cache: tuple[float, str, bool, bool] = (-1.0, "", False, False)
_prov_lock = threading.Lock()


def _provider_settings() -> tuple[str, bool, bool]:
    global _prov_cache
    try:
        mtime = _KEY_FILE.stat().st_mtime
    except OSError:
        return "", False, False

    with _prov_lock:
        if _prov_cache[0] == mtime:
            return _prov_cache[1], _prov_cache[2], _prov_cache[3]

    from memory.config_manager import (
        get_local_only, get_pipeline, get_sidecar_first, get_sidecar_provider,
    )
    local_only = get_local_only()
    try:
        pid, first = get_sidecar_provider(), get_sidecar_first()
        if local_only:
            pid = pid or str(get_pipeline().get("llm") or "").strip()
            first = True
    except Exception as e:
        print(f"[Gemini] provider settings unavailable: {type(e).__name__}: {e}")
        pid, first = "", local_only

    with _prov_lock:
        _prov_cache = (mtime, pid, first, local_only)
    return pid, first, local_only


def _provider_rungs(tier: str) -> tuple[str, ...]:
    if tier == SEARCH:
        return ()
    pid, _, _ = _provider_settings()
    return (PROVIDER_PREFIX + pid,) if pid else ()


def _provider_first() -> bool:
    return _provider_settings()[1]


def _local_provider(candidates) -> str:
    from memory.config_manager import get_provider_config
    from providers import registry

    seen = set()
    for pid in candidates:
        pid = str(pid or "").strip()
        if not pid or pid in seen:
            continue
        seen.add(pid)
        decl = registry.get_declaration(pid)
        if not decl or decl.get("kind") != "llm":
            continue
        local = registry.catalog_entry(pid).get("local")
        if local is None:
            from providers.llm_openai import _is_own_hardware
            local = _is_own_hardware(
                str(get_provider_config(pid).get("base_url") or ""))
        if local:
            return pid
    return ""


def _to_openai_messages(contents, config) -> tuple[list[dict], Optional[float]]:
    from providers.llm_openai import parts_to_openai

    system = ""
    temperature = None
    if config is not None:
        si = getattr(config, "system_instruction", None) or (
            config.get("system_instruction") if isinstance(config, dict) else None)
        if si:
            system = si if isinstance(si, str) else str(si)
        t = getattr(config, "temperature", None) if not isinstance(config, dict) \
            else config.get("temperature")
        if t is not None:
            temperature = float(t)

    items = contents if isinstance(contents, (list, tuple)) else [contents]
    messages: list[dict] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": parts_to_openai(list(items))})
    return messages, temperature


def _provider_call(model: str, contents, config, timeout_ms: int):
    from memory.config_manager import get_provider_config
    from providers import registry

    pid = model[len(PROVIDER_PREFIX):]
    cfg = get_provider_config(pid)
    missing = registry.missing_fields(pid, cfg)
    if missing:
        raise RuntimeError(f"404 not configured: {', '.join(missing)}")

    llm = registry.build(pid, cfg)
    messages, temperature = _to_openai_messages(contents, config)
    text_out, _calls = llm.complete(
        messages, tools=None,
        timeout=max(MIN_TIMEOUT_MS, int(timeout_ms)) / 1000.0,
        temperature=temperature)
    if not (text_out or "").strip():
        raise RuntimeError("the provider returned an empty answer")
    return _Reply(text_out)


def call(contents, tier: str = FAST, config=None,
         timeout_ms: int = DEFAULT_TIMEOUT_MS, key: str = "",
         provider: str = "", force_gemini: bool = False):
    pid, _, local_only = _provider_settings()
    if local_only:
        if force_gemini:
            print("[Gemini] Cloud generation is disabled by LOCAL ONLY.")
            return None
        if tier == SEARCH:
            print("[Local] Grounded search is unavailable in local-only mode.")
            return None
        try:
            from memory.config_manager import get_pipeline, get_sidecar_provider
            pipeline_llm = str(get_pipeline().get("llm") or "").strip()
            local_id = _local_provider((
                provider, get_sidecar_provider(), pid, pipeline_llm,
            ))
        except Exception as e:
            print(f"[Local] Could not resolve a local model: {type(e).__name__}: {e}")
            return None
        if not local_id:
            print("[Local] No local language model is configured; Gemini is disabled.")
            return None
        ladder = (PROVIDER_PREFIX + local_id,)
        rungs = ladder
    else:
        ladder = _LADDERS.get(tier)
        if ladder is None:
            ladder = (tier,) + tuple(m for m in _LADDERS[SMART] if m != tier)

        rungs = () if force_gemini else _provider_rungs(tier)
        if rungs:
            ladder = (rungs + tuple(ladder)) if _provider_first() \
                else (tuple(ladder) + rungs)

        if provider and not force_gemini:
            chosen = PROVIDER_PREFIX + provider
            rungs = (chosen,) + tuple(r for r in rungs if r != chosen)
            ladder = (chosen,) + tuple(m for m in ladder if m != chosen)

    resolved_key = "" if local_only else (key or api_key())
    if not local_only and not resolved_key:
        if not rungs:
            print("[Gemini] no Gemini API key is configured")
            return None
        ladder = rungs

    if _carries_recording(contents):
        ladder = tuple(m for m in ladder
                       if m != LIVE and not m.startswith(PROVIDER_PREFIX))
        if not ladder:
            print("[Gemini] nothing on this ladder can read a recording")
            return None

    cl = None
    tried = [m for m in ladder if not _cooling(m)] or list(ladder)
    for model in tried:
        try:
            if model == LIVE:
                reply = _live_call(contents, config, timeout_ms, resolved_key)
                if reply is not None:
                    return reply
                raise RuntimeError("the Live turn came back empty")
            if model.startswith(PROVIDER_PREFIX):
                return _provider_call(model, contents, config, timeout_ms)
            if cl is None:
                cl = client(timeout_ms=timeout_ms, key=resolved_key)
            kwargs = {"model": model, "contents": contents}
            if config is not None:
                kwargs["config"] = config
            return cl.models.generate_content(**kwargs)
        except Exception as e:
            msg = str(e)
            if is_quota_error(msg):
                _cool(model)
                print(f"[Gemini] {model}: out of quota — skipping it for "
                      f"{_COOLDOWN_SECONDS // 60} minutes")
            elif is_gone_error(msg):
                _cool(model, _GONE_SECONDS)
                print(f"[Gemini] {model}: unavailable to this key — set aside")
            elif is_unavailable_error(msg):
                _cool(model, _UNAVAILABLE_SECONDS)
                print(f"[Gemini] {model}: not answering — resting it for "
                      f"{_UNAVAILABLE_SECONDS // 60} minutes")
            else:
                print(f"[Gemini] {model}: {type(e).__name__}: {msg[:140]}")
    return None


def text(contents, tier: str = FAST, config=None,
         timeout_ms: int = DEFAULT_TIMEOUT_MS, key: str = "", default: str = "") -> str:
    resp = call(contents, tier=tier, config=config,
                timeout_ms=timeout_ms, key=key)
    if resp is None:
        return default
    return (getattr(resp, "text", None) or "").strip() or default


_THINK_RE = re.compile(r"(?is)<think(?:ing)?>.*?</think(?:ing)?>")
_FENCE_RE = re.compile(r"```(?:json|JSON)?\s*(.*?)```", re.S)


def parse_json(raw: str, default=None):
    if not raw:
        return default
    body = _THINK_RE.sub("", raw)
    candidates = [m.group(1) for m in _FENCE_RE.finditer(body)] + [body]
    decoder = json.JSONDecoder()
    for cand in candidates:
        tried = 0
        for i, ch in enumerate(cand):
            if ch not in "[{":
                continue
            try:
                value, _end = decoder.raw_decode(cand, i)
            except ValueError:
                tried += 1
                if tried > 200:
                    break
                continue
            return value
    return default


def as_json(contents, tier: str = FAST, config=None,
            timeout_ms: int = DEFAULT_TIMEOUT_MS, key: str = "", default=None):
    raw = text(contents, tier=tier, config=config, timeout_ms=timeout_ms, key=key)
    if not raw:
        return default
    value = parse_json(raw, default=_MISSING)
    if value is _MISSING:
        print(f"[Gemini] reply was not JSON: {raw[:160]!r}")
        return default
    return value


_MISSING = object()
