"""
Dictionary Lookup plugin for JARVIS.
Provides definitions, word origins (etymology), and translations using core.gemini
with thread-safe UI panel integration.
"""
from core import gemini

PLUGIN = {
    "name": "dictionary_lookup",
    "description": (
        "Provides dictionary definitions, word origins (etymology), and translations for words or phrases. "
        "Use this plugin when the user asks to define a word, check etymology or origin, or translate a word or phrase."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "word": {
                "type": "STRING",
                "description": "The word or phrase to look up, define, trace origin for, or translate."
            },
            "action": {
                "type": "STRING",
                "description": "Action type: 'define', 'etymology' (origin), or 'translate'. Defaults to 'define'.",
                "enum": ["define", "etymology", "translate"]
            },
            "target_language": {
                "type": "STRING",
                "description": "Target language if action is 'translate' (e.g., 'Spanish', 'French', 'Swedish', 'English')."
            }
        },
        "required": ["word"]
    }
}


def run(parameters: dict, player=None, session_memory=None) -> str:
    word = (parameters.get("word") or "").strip()
    action = (parameters.get("action") or "define").strip().lower()
    target_language = (parameters.get("target_language") or "").strip()

    if not word:
        return "Sir, please specify a word or phrase to look up."

    prompt = (
        f"You are Bob dictionary service. Analyze the query for: '{word}'.\n"
        f"Primary requested aspect: {action}.\n"
    )
    if target_language:
        prompt += f"Target translation language: {target_language}.\n"

    prompt += (
        "\nProvide a JSON response with two keys:\n"
        '1. "spoken": A concise 1-2 sentence spoken explanation for the user, addressing them as sir.\n'
        '2. "detailed": A neatly formatted multi-line summary (including definition, phonetics/part of speech, origin/etymology, and translations if applicable) for UI display.'
    )

    try:
        data = None
        try:
            data = gemini.as_json(prompt, tier=gemini.FAST)
        except Exception as e:
            print(f"[DictionaryLookup] Gemini JSON query error: {e}")

        spoken_summary = ""
        detailed_report = ""

        if isinstance(data, dict):
            spoken_summary = data.get("spoken", "").strip()
            detailed_report = data.get("detailed", "").strip()

        if not spoken_summary:
            fallback_text = gemini.text(
                f"Provide a concise 1-2 sentence definition or explanation for '{word}' ({action}):",
                tier=gemini.FAST,
            )
            spoken_summary = (
                fallback_text.strip()
                if fallback_text
                else f"I have looked up the details for '{word}', sir."
            )

        if not detailed_report:
            detailed_report = (
                f"Dictionary Lookup: {word.title()}\n"
                f"{'─' * 40}\n"
                f"Word: {word}\n"
                f"Action: {action.title()}\n"
            )
            if target_language:
                detailed_report += f"Target Language: {target_language}\n"
            detailed_report += f"\nSummary:\n{spoken_summary}"

        if player:
            try:
                title = f"Dictionary — {word.title()}"
                player.show_content(title, detailed_report)
                player.write_log(f"BOB: Dictionary lookup for '{word}'.")
            except Exception as e:
                print(f"[DictionaryLookup] Error updating UI: {e}")

        return spoken_summary

    except Exception as e:
        err_msg = f"Sir, dictionary lookup encountered an error for '{word}': {e}"
        if player:
            try:
                player.write_log(f"BOB: {err_msg}")
            except Exception:
                pass
        return err_msg
