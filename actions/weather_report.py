from actions.web_search import web_search
from core import gemini


def weather_action(
    parameters: dict,
    player=None,
    session_memory=None,
) -> str:
    city = parameters.get("city")
    when = parameters.get("time", "today")

    if not city or not isinstance(city, str) or not city.strip():
        msg = "Sir, the city is missing for the weather report."
        _log(msg, player)
        return msg

    city = city.strip()
    when = (when or "today").strip()

    _log(f"Fetching weather report for {city} ({when})...", player)

    search_query = f"current weather forecast in {city} {when}".strip()
    try:
        search_results = web_search({"query": search_query})
    except Exception as e:
        msg = f"Sir, I was unable to search for the weather in {city}: {e}"
        _log(msg, player)
        return msg

    if not search_results or "failed" in str(search_results).lower():
        msg = f"Sir, I could not retrieve weather data for {city}."
        _log(msg, player)
        return msg

    prompt = (
        f"You are Bob. Based on the following weather search data for {city} ({when}):\n\n"
        f"{search_results}\n\n"
        "Provide a weather report JSON object with two keys:\n"
        '1. "spoken": A concise 1-2 sentence spoken response for the user (addressing the user as sir, mentioning temperature and conditions).\n'
        '2. "detailed": A neatly formatted multi-line summary of the weather (temperature, conditions, humidity, wind, forecast) suitable for UI display.'
    )

    data = None
    try:
        data = gemini.as_json(prompt, tier=gemini.FAST)
    except Exception as e:
        print(f"[Weather] Gemini JSON parsing error: {e}")

    spoken_summary = ""
    detailed_report = ""

    if isinstance(data, dict):
        spoken_summary = data.get("spoken", "")
        detailed_report = data.get("detailed", "")

    if not spoken_summary:
        fallback_text = gemini.text(
            f"Summarize the weather in {city} ({when}) concisely in 1-2 sentences for spoken output:\n{search_results}",
            tier=gemini.FAST,
        )
        spoken_summary = (
            fallback_text.strip()
            if fallback_text
            else f"Weather report for {city} has been retrieved, sir."
        )

    if not detailed_report:
        detailed_report = (
            f"Weather Report: {city.title()} ({when})\n"
            f"{'─' * 40}\n"
            f"{search_results}"
        )

    if player:
        try:
            player.show_content(f"Weather Report — {city.title()}", detailed_report)
            player.write_log(f"BOB: Weather report retrieved for {city}.")
        except Exception as e:
            print(f"[Weather] Error updating UI: {e}")

    if session_memory:
        try:
            session_memory.set_last_search(query=search_query, response=spoken_summary)
        except Exception:
            pass

    return spoken_summary


def _log(message: str, player=None) -> None:
    print(f"[Weather] {message}")
    if player:
        try:
            player.write_log(f"BOB: {message}")
        except Exception:
            pass


# ── Tool declaration (auto-discovered by core/action_loader.py) ──────────────
TOOL = {
    "name": "weather_report",
    "description": "Fetches real-time weather details and forecasts for a specified city via web search and summarizes them.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "city": {
                "type": "STRING",
                "description": "City name"
            },
            "time": {
                "type": "STRING",
                "description": "Time or day for the forecast (e.g., 'today', 'tomorrow', 'this weekend')"
            }
        },
        "required": [
            "city"
        ]
    },
    "handler": weather_action,
}
