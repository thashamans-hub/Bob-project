"""
Notes Manager — a simple, per-user plugin for storing and retrieving quick notes.
Notes are persisted in the user's long-term memory.
"""
import json
import threading
import time
from core import gemini
import memory.memory_manager as mm

PLUGIN = {
    "name": "notes_manager",
    "description": (
        "Manages quick user notes. Use this to add, read, search, or clear notes. "
        "Do not use this for long-term project configuration or sensitive data."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Action to perform: 'add', 'read', 'search', or 'clear'",
                "enum": ["add", "read", "search", "clear"],
            },
            "content": {
                "type": "STRING",
                "description": "The note text (required for 'add' and 'search')"
            }
        },
        "required": ["action"],
    },
}

_NOTES_LOCK = threading.Lock()

def _get_notes() -> list[str]:
    with _NOTES_LOCK:
        try:
            mem = mm.load_memory()
            notes_dict = mem.get("notes", {})
            return [content for _, content in sorted(notes_dict.items())]
        except Exception:
            return []

def _update_notes(content: str):
    with _NOTES_LOCK:
        try:
            timestamp = str(time.time_ns())
            mm.update_memory({"notes": {timestamp: content}})
        except Exception as e:
            print(f"[NotesManager] Failed to update memory: {e}")

def run(parameters: dict, player=None, session_memory=None) -> str:
    action = str(parameters.get("action", "read")).strip().lower()
    content = str(parameters.get("content", "")).strip()
    
    try:
        if action == "add":
            if not content:
                return "Sir, please provide the text you would like to add to your notes."
            _update_notes(content)
            if player:
                player.write_log(f"BOB: Note added: {content[:30]}...")
            return "Note added, sir."

        elif action == "read":
            notes = _get_notes()
            if not notes:
                return "You have no saved notes, sir."
            
            report = "Current Notes:\n" + "\n".join(f"• {n}" for n in notes)
            if player:
                player.show_content("Your Notes", report)
                player.write_log("BOB: Displayed all notes.")
            return "I have displayed your notes on the screen, sir."

        elif action == "search":
            if not content:
                return "Please specify what you are looking for in your notes, sir."
            notes = _get_notes()
            if not notes:
                return "You have no saved notes to search, sir."

            matches = [n for n in notes if content.lower() in n.lower()]
            
            if not matches:
                return f"I could not find any notes matching '{content}', sir."

            if len(matches) > 10:
                prompt = (
                    f"The user is searching for '{content}' in their notes. "
                    "Return a JSON array of the most relevant notes from this list:\n" 
                    + json.dumps(matches)
                )
                results = gemini.as_json(prompt, tier=gemini.FAST)
            else:
                results = matches

            if not results or not isinstance(results, list):
                results = matches

            report = f"Search Results for '{content}':\n" + "\n".join(f"• {r}" for r in results)
            if player:
                player.show_content("Note Search", report)
                player.write_log(f"BOB: Searched notes for '{content}'.")
            count = len(results)
            noun = "matching note" if count == 1 else "matching notes"
            summarized_matches = "; ".join(f"'{r}'" for r in results[:3])
            if count > 3:
                summarized_matches += f" and {count - 3} more"
            return f"Found {count} {noun} for '{content}': {summarized_matches}, sir."

        elif action == "clear":
            with _NOTES_LOCK:
                mm.update_memory({'notes': {}})
            if player:
                player.write_log("BOB: Notes cleared.")
            return "All notes have been cleared, sir."

        return "Unknown action, sir."

    except Exception as e:
        return f"Sir, the notes manager encountered an error: {e}"
