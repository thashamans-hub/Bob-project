from datetime import datetime
import time
import re
import json
import hashlib
from pathlib import Path
from actions import web_search
import memory.memory_manager as mm

_topic_monitors_path = Path(__file__).resolve().parent.parent / "config" / "topic_monitors.json"

def _load():
    try:
        with open(_topic_monitors_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def _save(monitors):
    try:
        _topic_monitors_path.parent.mkdir(parents=True, exist_ok=True)
        with open(_topic_monitors_path, 'w', encoding='utf-8') as f:
            json.dump(monitors, f, indent=2)
    except Exception as e:
        print(f"Failed to save monitors: {e}")

def _log_to_notes(msg, player=None):
    try:
        content = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
        mm.update_memory({"notes": {str(time.time_ns()): content}})
        if player:
            player.write_log(f"BOB: {msg}")
    except Exception as e:
        print(f"Log error: {e}")

def _title_hash(title):
    return hashlib.sha256(title.encode('utf-8')).hexdigest()

# --- CHECK LOGIC ---
def check_all(player=None):
    monitors = _load()
    if not monitors:
        return []

    today   = datetime.now().strftime("%Y-%m-%d")
    alerts  = []
    changed = False

    for slug, data in monitors.items():
        if data.get("last_check") == today:
            continue

        topic = data.get("topic", slug)
        try:
            news_output = web_search.web_search({"query": topic, "mode": "news"})
            if not news_output or "No news found" in news_output:
                monitors[slug]["last_check"] = today
                changed = True
                continue

            lines = [l.strip() for l in news_output.split("\n") if l.strip()]
            title = ""
            source = ""

            for line in lines:
                match = re.match(r"^[\d]+[.\)\-]\s*(.*)", line)
                if match:
                    content = match.group(1)
                    src_match = re.search(r"\[(.*?)\]", content)
                    if src_match:
                        source = src_match.group(1)
                        content = re.sub(r"\s*\[.*?\]", "", content)
                    title = content.strip()
                    break
            
            if not title and lines:
                title = lines[0]

            if not title:
                monitors[slug]["last_check"] = today
                changed = True
                continue

            h = _title_hash(title)
            monitors[slug]["last_check"] = today
            changed = True

            if h == data.get("last_hash"):
                continue

            monitors[slug]["last_hash"] = h
            update_msg = f"Topic: {topic} | Headline: {title}"
            if source:
                update_msg += f" | Source: {source}"
            
            _log_to_notes(f"Headline Update — {update_msg}", player)
            alerts.append(update_msg)

        except Exception as e:
            _log_to_notes(f"Check failed for '{topic}': {e}", player)

    if changed:
        _save(monitors)
    return alerts

# --- ACTION LOGIC ---
def add_monitor(topic):
    try:
        monitors = _load()
        today = datetime.now().strftime("%Y-%m-%d")
        if topic in monitors:
            monitors[topic]["last_check"] = today
        monitors[topic] = {"topic": topic, "last_check": None, "last_hash": None}
        _save(monitors)
        return f"Started monitoring '{topic}', sir."
    except Exception as e:
        return f"Sir, failed to start monitoring '{topic}': {str(e)}"

def remove_monitor(topic):
    try:
        monitors = _load()
        if topic in monitors:
            del monitors[topic]
            _save(monitors)
            return f"Stopped monitoring '{topic}', sir."
        return f"Sir, you are not currently monitoring '{topic}'."
    except Exception as e:
        return f"Sir, failed to stop monitoring '{topic}': {str(e)}"

def list_monitors():
    try:
        monitors = _load()
        return sorted([data.get("topic") or slug for slug, data in monitors.items()])
    except Exception:
        return []

def topic_monitor_action(parameters: dict, player=None, session_memory=None) -> str:
    action = (parameters.get("action") or "list").strip().lower()
    topic = (parameters.get("topic") or "").strip()
    try:
        if action == "add":
            return f"{add_monitor(topic)}, sir."
        elif action == "remove":
            return f"{remove_monitor(topic)}, sir."
        elif action == "list":
            topics = list_monitors()
            if not topics:
                return "Sir, you are not currently monitoring any news topics."
            report = f"Monitored Topics:\n" + "\n".join(f"• {t}" for t in topics)
            if player:
                player.show_content("Monitored Topics", report)
            return f"You are monitoring {len(topics)} topics, sir."
        elif action == "check":
            alerts = check_all(player)
            if not alerts:
                return "Checked topics, no new updates, sir."
            return f"Checked topics, {len(alerts)} updates logged, sir."
        return f"Sir, I do not recognize the monitor action '{action}'."
    except Exception as e:
        return f"Sir, the topic monitor action failed: {e}"

TOOL = {
    "name": "topic_monitor",
    "description": "Manages news topic monitoring. Results are logged to memory.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "enum": ["add", "remove", "list", "check"]},
            "topic": {"type": "STRING"}
        },
        "required": ["action"]
    },
    "handler": topic_monitor_action,
}
