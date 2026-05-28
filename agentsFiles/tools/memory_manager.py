import json
from datetime import datetime
from pathlib import Path


class MemoryManager:
    def __init__(self, base_path: str = "/home/gavin/Projects/ollama-agents/agent_memory"):
        self.base_path = Path(base_path).resolve()
        self.base_path.mkdir(parents=True, exist_ok=True)

        self.chat_log = self.base_path / "chat_history.jsonl"
        self.project_notes = self.base_path / "project_notes.jsonl"
        self.script_index = self.base_path / "script_index.jsonl"

    def _now(self) -> str:
        return datetime.now().isoformat(timespec="seconds")

    def _append_jsonl(self, path: Path, data: dict) -> None:
        with path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(data) + "\n")

    def log_chat(self, user_message: str, agent_response: str) -> str:
        """
        Save a chat exchange.
        """
        data = {
            "timestamp": self._now(),
            "user_message": user_message,
            "agent_response": agent_response,
        }

        self._append_jsonl(self.chat_log, data)
        return "Chat saved to memory."

    def save_project_note(self, note: str, category: str = "general") -> str:
        """
        Save an important project note.
        """
        data = {
            "timestamp": self._now(),
            "category": category,
            "note": note,
        }

        self._append_jsonl(self.project_notes, data)
        return "Project note saved."

    def log_script_action(self, filename: str, action: str, details: str = "") -> str:
        """
        Save a record of a script being created, updated, deleted, or inspected.
        """
        data = {
            "timestamp": self._now(),
            "filename": filename,
            "action": action,
            "details": details,
        }

        self._append_jsonl(self.script_index, data)
        return "Script action saved."

    def search_memory(self, keyword: str, limit: int = 10) -> str:
        """
        Search chat history, project notes, and script index.
        """
        keyword_lower = keyword.lower()
        results = []

        for path in [self.chat_log, self.project_notes, self.script_index]:
            if not path.exists():
                continue

            with path.open("r", encoding="utf-8") as file:
                for line in file:
                    try:
                        data = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    text = json.dumps(data).lower()

                    if keyword_lower in text:
                        data["_source"] = path.name
                        results.append(data)

        return json.dumps(results[-limit:], indent=2)

    def list_script_history(self, limit: int = 20) -> str:
        """
        List recent script actions.
        """
        if not self.script_index.exists():
            return "No script history found."

        entries = []

        with self.script_index.open("r", encoding="utf-8") as file:
            for line in file:
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

        return json.dumps(entries[-limit:], indent=2)

    def get_context_summary(self, limit: int = 10) -> str:
        """
        Return recent memory context for the agent prompt.
        """
        context = {
            "recent_project_notes": [],
            "recent_script_actions": [],
        }

        if self.project_notes.exists():
            with self.project_notes.open("r", encoding="utf-8") as file:
                notes = [json.loads(line) for line in file if line.strip()]
                context["recent_project_notes"] = notes[-limit:]

        if self.script_index.exists():
            with self.script_index.open("r", encoding="utf-8") as file:
                scripts = [json.loads(line) for line in file if line.strip()]
                context["recent_script_actions"] = scripts[-limit:]

        return json.dumps(context, indent=2)


def get_memory_tool_schemas():
    return [
        {
            "type": "function",
            "function": {
                "name": "save_project_note",
                "description": "Save an important project memory or note for later",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "note": {
                            "type": "string",
                            "description": "The note to remember",
                        },
                        "category": {
                            "type": "string",
                            "description": "Category such as project, bug, script, setup, idea, or reminder",
                        },
                    },
                    "required": ["note"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "search_memory",
                "description": "Search previous chats, project notes, and script history",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "keyword": {
                            "type": "string",
                            "description": "Keyword or phrase to search memory for",
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Maximum number of results",
                        },
                    },
                    "required": ["keyword"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "list_script_history",
                "description": "List recent scripts created, changed, deleted, or inspected by the coding agent",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "limit": {
                            "type": "integer",
                            "description": "Maximum number of script history entries",
                        }
                    },
                    "required": [],
                },
            },
        },
    ]