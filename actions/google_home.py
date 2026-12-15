"""Google Home / Smart Home control for Bob.

Supports two practical backends configured in config/api_keys.json:
- Home Assistant:  home_assistant_url, home_assistant_token
- Webhook/Routine: google_home_webhook_url (receives JSON POST)

This gives Bob a real bridge for lights, switches, scenes, and routines.
"""

from __future__ import annotations

import json
import urllib.request
import urllib.error
from pathlib import Path


def _load_config() -> dict:
    try:
        from memory.config_manager import load_api_keys
        return load_api_keys() or {}
    except Exception:
        pass
    try:
        base = Path(__file__).resolve().parent.parent
        p = base / "config" / "api_keys.json"
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}


def _post_json(url: str, payload: dict, headers: dict | None = None, timeout: int = 15) -> tuple[int, str]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return resp.status, body
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace") if hasattr(e, "read") else str(e)
        return e.code, body
    except Exception as e:
        return 0, str(e)


def _get_json(url: str, headers: dict | None = None, timeout: int = 15) -> tuple[int, str]:
    req = urllib.request.Request(url, method="GET")
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return resp.status, body
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace") if hasattr(e, "read") else str(e)
        return e.code, body
    except Exception as e:
        return 0, str(e)


def _ha_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


def _ha_call_service(base_url: str, token: str, domain: str, service: str, payload: dict) -> str:
    url = base_url.rstrip("/") + f"/api/services/{domain}/{service}"
    status, body = _post_json(url, payload, headers=_ha_headers(token))
    if 200 <= status < 300:
        return f"OK: Home Assistant {domain}.{service} executed for {payload.get('entity_id', 'target')}."
    return f"Home Assistant error ({status}): {body[:300]}"


def _normalize_entity(device: str) -> str:
    d = (device or "").strip()
    return d


def google_home_action(parameters: dict, player=None, session_memory=None) -> str:
    cfg = _load_config()
    action = str(parameters.get("action") or "").strip().lower()
    device = str(parameters.get("device") or parameters.get("entity_id") or "").strip()
    value = parameters.get("value")
    room = str(parameters.get("room") or "").strip()
    routine = str(parameters.get("routine") or "").strip()

    ha_url = str(cfg.get("home_assistant_url") or "").strip()
    ha_token = str(cfg.get("home_assistant_token") or "").strip()
    webhook = str(cfg.get("google_home_webhook_url") or "").strip()

    if action in {"status", "config", "list"}:
        modes = []
        if ha_url and ha_token:
            modes.append("Home Assistant")
        if webhook:
            modes.append("Webhook")
        if not modes:
            return (
                "Smart Home is not configured yet. Add one of these to config/api_keys.json:\n"
                "- home_assistant_url + home_assistant_token (recommended for Google Home/Nest devices via Home Assistant)\n"
                "- google_home_webhook_url (for routines/webhook triggers)\n"
                "Then ask again, e.g. 'turn on living room lights'."
            )
        return "Smart Home configured: " + ", ".join(modes) + "."

    if action in {"test", "test_connection"}:
        if ha_url and ha_token:
            url = ha_url.rstrip("/") + "/api/"
            req = urllib.request.Request(url, headers=_ha_headers(ha_token), method="GET")
            try:
                with urllib.request.urlopen(req, timeout=10) as resp:
                    body = resp.read().decode("utf-8", errors="replace")
                return f"OK: Home Assistant reachable ({url}). {body[:120]}"
            except Exception as e:
                return f"Home Assistant test failed: {e}"
        if webhook:
            return "Webhook configured. Send a run_routine action to test end-to-end delivery."
        return "No smart home backend configured. Set home_assistant_url+home_assistant_token or google_home_webhook_url."

    if not action:
        return "Missing action. Use status, test, get_state, list_entities, turn_on, turn_off, toggle, set_brightness, set_temperature, activate_scene, or run_routine."

    # Webhook routine path
    if action in {"run_routine", "routine", "webhook"} or (webhook and not (ha_url and ha_token)):
        if not webhook:
            return "No webhook configured. Set google_home_webhook_url in config/api_keys.json."
        payload = {
            "action": action,
            "device": device,
            "value": value,
            "room": room,
            "routine": routine or device,
            "source": "bob",
        }
        status, body = _post_json(webhook, payload)
        if 200 <= status < 300:
            return f"OK: Webhook routine sent ({routine or device or action})."
        return f"Webhook error ({status}): {body[:300]}"

    # Home Assistant path
    if not (ha_url and ha_token):
        return (
            "Home Assistant is not configured. Set home_assistant_url and home_assistant_token in config/api_keys.json. "
            "For Google Home devices, connect them through Home Assistant and expose entities."
        )

    if action in {"get_state", "state"}:
        if not entity:
            return "Missing device/entity_id for get_state."
        url = ha_url.rstrip("/") + f"/api/states/{entity}"
        status, body = _get_json(url, headers=_ha_headers(ha_token))
        if 200 <= status < 300:
            try:
                data = json.loads(body)
                state = data.get("state")
                name = (data.get("attributes") or {}).get("friendly_name") or entity
                return f"{name} ({entity}): {state}"
            except Exception:
                return body[:300]
        return f"Home Assistant error ({status}): {body[:300]}"

    if action in {"list_entities", "list_devices", "entities"}:
        url = ha_url.rstrip("/") + "/api/states"
        status, body = _get_json(url, headers=_ha_headers(ha_token))
        if 200 <= status < 300:
            try:
                data = json.loads(body)
                domain_filter = str(parameters.get("domain") or "").strip().lower()
                items = []
                for it in data if isinstance(data, list) else []:
                    eid = str(it.get("entity_id") or "")
                    if not eid: 
                        continue
                    if domain_filter and not eid.startswith(domain_filter + "."):
                        continue
                    name = (it.get("attributes") or {}).get("friendly_name") or eid
                    state = it.get("state")
                    items.append(f"{eid} | {name} | {state}")
                if not items:
                    return "No entities found" + (f" for domain '{domain_filter}'." if domain_filter else ".")
                head = items[:40]
                more = f"\n... and {len(items)-40} more" if len(items) > 40 else ""
                return "Entities:\n" + "\n".join(head) + more
            except Exception:
                return body[:300]
        return f"Home Assistant error ({status}): {body[:300]}"

    if action in {"call_service", "service"}:
        domain = str(parameters.get("domain") or parameters.get("service_domain") or "").strip().lower()
        service = str(parameters.get("service") or parameters.get("service_name") or "").strip().lower()
        if not domain or not service:
            return "Missing domain/service for call_service. Example: domain='light', service='turn_on'."
        payload = parameters.get("data") if isinstance(parameters.get("data"), dict) else {}
        if not isinstance(payload, dict):
            payload = {}
        payload = dict(payload)
        if entity:
            payload.setdefault("entity_id", entity)
        return _ha_call_service(ha_url, ha_token, domain, service, payload)

    entity = _normalize_entity(device)
    if action in {"turn_on", "on"}:
        if not entity:
            return "Missing device/entity_id for turn_on."
        domain = entity.split(".", 1)[0] if "." in entity else "homeassistant"
        service = "turn_on"
        payload = {"entity_id": entity}
        return _ha_call_service(ha_url, ha_token, domain, service, payload)

    if action in {"turn_off", "off"}:
        if not entity:
            return "Missing device/entity_id for turn_off."
        domain = entity.split(".", 1)[0] if "." in entity else "homeassistant"
        service = "turn_off"
        payload = {"entity_id": entity}
        return _ha_call_service(ha_url, ha_token, domain, service, payload)

    if action in {"toggle"}:
        if not entity:
            return "Missing device/entity_id for toggle."
        domain = entity.split(".", 1)[0] if "." in entity else "homeassistant"
        return _ha_call_service(ha_url, ha_token, domain, "toggle", {"entity_id": entity})

    if action in {"set_brightness", "brightness"}:
        if not entity:
            return "Missing light entity_id for set_brightness."
        try:
            brightness = int(value)
        except Exception:
            return "Missing/invalid value for brightness (0-100 or 0-255)."
        if 0 <= brightness <= 100:
            brightness_pct = brightness
            payload = {"entity_id": entity, "brightness_pct": brightness_pct}
        else:
            payload = {"entity_id": entity, "brightness": max(0, min(255, brightness))}
        domain = entity.split(".", 1)[0] if "." in entity else "light"
        return _ha_call_service(ha_url, ha_token, domain, "turn_on", payload)

    if action in {"set_temperature", "temperature"}:
        if not entity:
            return "Missing climate entity_id for set_temperature."
        try:
            temp = float(value)
        except Exception:
            return "Missing/invalid value for temperature."
        domain = entity.split(".", 1)[0] if "." in entity else "climate"
        return _ha_call_service(ha_url, ha_token, domain, "set_temperature", {"entity_id": entity, "temperature": temp})

    if action in {"activate_scene", "scene"}:
        scene = entity or routine
        if not scene:
            return "Missing scene entity_id/routine for activate_scene."
        domain = scene.split(".", 1)[0] if "." in scene else "scene"
        service = "turn_on" if domain == "scene" else "turn_on"
        return _ha_call_service(ha_url, ha_token, domain, service, {"entity_id": scene})

    if action in {"run_routine", "routine"}:
        # HA script/automation fallback
        target = entity or routine
        if not target:
            return "Missing script/automation/routine name."
        if "." in target:
            domain = target.split(".", 1)[0]
            return _ha_call_service(ha_url, ha_token, domain, "turn_on", {"entity_id": target})
        # try script.<name>
        return _ha_call_service(ha_url, ha_token, "script", "turn_on", {"entity_id": f"script.{target}"})

    return (
        f"Unknown action '{action}'. Supported: status, test, get_state, list_entities, turn_on, turn_off, toggle, "
        "set_brightness, set_temperature, activate_scene, run_routine, call_service."
    )


TOOL = {
    "name": "google_home",
    "description": (
        "Control Google Home / smart home devices through Home Assistant or a configured webhook. "
        "Use for lights, switches, scenes, thermostat, and routines. "
        "Requires config/api_keys.json: home_assistant_url+home_assistant_token (recommended) or google_home_webhook_url."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "status, test, get_state, list_entities, turn_on, turn_off, toggle, set_brightness, set_temperature, activate_scene, run_routine, call_service",
            },
            "device": {
                "type": "STRING",
                "description": "Home Assistant entity_id (e.g. light.living_room) or device/routine name",
            },
            "value": {
                "type": "STRING",
                "description": "Optional value (brightness 0-100, temperature, etc.)",
            },
            "room": {
                "type": "STRING",
                "description": "Optional room name for webhook payloads",
            },
            "routine": {
                "type": "STRING",
                "description": "Optional routine/scene/script name",
            },
            "domain": {
                "type": "STRING",
                "description": "Entity domain filter for list_entities, or service domain for call_service (e.g. light, switch, climate)",
            },
            "service": {
                "type": "STRING",
                "description": "Home Assistant service name for call_service (e.g. turn_on, turn_off, toggle)",
            },
            "data": {
                "type": "OBJECT",
                "description": "Optional service data payload for call_service (JSON object)",
                "properties": {},
            },
        },
        "required": ["action"],
    },
    "handler": google_home_action,
}
