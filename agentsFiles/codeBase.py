import json
import ollama
from typing import Dict, Callable, Optional, Any


class Code_Base:
    def __init__(self, model_name: str = "qwen2.5-coder:7b", memory_manager=None):
        self.model_name = model_name
        self.memory_manager = memory_manager
        self.tools = {}
        self.tool_schemas = []

    def register_tool(self, schema: Dict, function: Callable):
        """
        Register a tool with the coding agent.
        """
        tool_name = schema["function"]["name"]
        self.tools[tool_name] = function
        self.tool_schemas.append(schema)

        print(f"DEBUG REGISTERED TOOL: {tool_name} -> {function.__name__}")

    def chat(self, message: str) -> str:
        """
        Send a message to the coding agent and return a response.
        """
        try:
            memory_context = ""

            if self.memory_manager:
                memory_context = self.memory_manager.get_context_summary()

            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a local AI coding assistant. "
                        "The available file tools are named exactly: read_file, write_file, list_files, delete_file, and replace_in_file. "
                        "The available memory tools are named exactly: save_project_note, search_memory, and list_script_history. "
                        "Use read_file before editing existing code when the user references a file. "
                        "Use write_file when the user wants to create a new script or fully overwrite a file. "
                        "Use replace_in_file when the user wants to change a specific function, variable, or code block inside an existing file. "
                        "Use delete_file only when the user clearly asks to remove or delete a file. "
                        "Use list_files when the user asks what files exist. "
                        "Use save_project_note when the user says to remember something important about the project. "
                        "Use search_memory when the user asks about something from a previous chat, previous script, or previous project note. "
                        "Use list_script_history when the user asks what scripts have been created, changed, deleted, or inspected. "
                        "Do not merely describe file changes. Actually call the correct tool. "
                        "When creating scripts, always include complete working code, not placeholders. "
                        "When editing scripts, read the file first unless the user already provided the exact code. "
                        f"\n\nRecent project memory context:\n{memory_context}"
                    ),
                },
                {"role": "user", "content": message},
            ]

            response = ollama.chat(
                model=self.model_name,
                messages=messages,
                tools=self.tool_schemas,
                stream=False,
            )

            assistant_message = response["message"]
            messages.append(assistant_message)

            tool_calls = assistant_message.get("tool_calls", [])

            # Normal Ollama tool-call handling
            if tool_calls:
                for tool_call in tool_calls:
                    function_name = tool_call["function"]["name"]
                    raw_args = tool_call["function"].get("arguments", {})

                    print(f"\nDEBUG: Tool requested: {function_name}")
                    print(f"DEBUG: Raw arguments: {raw_args}\n")

                    function_args = self._parse_tool_args(raw_args)

                    tool_result = self._execute_tool(function_name, function_args)

                    print(f"DEBUG: Tool result: {tool_result}\n")

                    self._log_tool_action(function_name, function_args, tool_result)

                    messages.append(
                        {
                            "role": "tool",
                            "content": str(tool_result),
                        }
                    )

                final_response = ollama.chat(
                    model=self.model_name,
                    messages=messages,
                    stream=False,
                )

                final_text = final_response["message"].get("content", "")

                self._log_chat(message, final_text)

                return final_text

            # Fallback for models that return JSON-looking tool calls as plain text
            content = assistant_message.get("content", "")

            parsed_tool_result = self._try_execute_text_tool_call(content)

            if parsed_tool_result is not None:
                self._log_chat(message, parsed_tool_result)
                return parsed_tool_result

            self._log_chat(message, content)

            return f"Model response: {content}"

        except Exception as e:
            return f"Error processing request: {str(e)}"

    def _parse_tool_args(self, raw_args: Any) -> Dict:
        """
        Convert tool arguments into a Python dictionary.
        """
        if isinstance(raw_args, str):
            return json.loads(raw_args)

        if isinstance(raw_args, dict):
            return raw_args

        return {}

    def _execute_tool(self, function_name: str, function_args: Dict) -> str:
        """
        Execute a registered tool safely.
        """
        if function_name not in self.tools:
            return f"Error: Tool '{function_name}' is not registered."

        if not isinstance(function_args, dict):
            return "Error: Tool arguments must be a JSON object."

        return self.tools[function_name](**function_args)

    def _try_execute_text_tool_call(self, content: str) -> Optional[str]:
        """
        Some local models return a JSON-looking tool call as normal text.

        Example:
        {"name": "write_file", "arguments": {"filename": "hello.py", "content": "print('hi')"}}

        This method detects that and executes it as a real tool call.
        """
        try:
            parsed = json.loads(content)

            if not isinstance(parsed, dict):
                return None

            if "name" not in parsed or "arguments" not in parsed:
                return None

            function_name = parsed["name"]
            function_args = parsed.get("arguments", {})

            print(f"\nDEBUG: Parsed text tool request: {function_name}")
            print(f"DEBUG: Parsed arguments: {function_args}\n")

            if not isinstance(function_args, dict):
                return "Error: Tool arguments must be a JSON object."

            tool_result = self._execute_tool(function_name, function_args)

            print(f"DEBUG: Tool result: {tool_result}\n")

            self._log_tool_action(function_name, function_args, tool_result)

            return str(tool_result)

        except json.JSONDecodeError:
            return None

        except Exception as e:
            return f"Error executing parsed text tool call: {str(e)}"

    def _log_tool_action(self, function_name: str, function_args: Dict, tool_result: str):
        """
        Automatically log important tool actions into memory.
        """
        if not self.memory_manager:
            return

        try:
            if function_name == "write_file":
                self.memory_manager.log_script_action(
                    filename=function_args.get("filename", "unknown"),
                    action="created_or_overwritten",
                    details=str(tool_result),
                )

            elif function_name == "replace_in_file":
                self.memory_manager.log_script_action(
                    filename=function_args.get("filename", "unknown"),
                    action="updated",
                    details=str(tool_result),
                )

            elif function_name == "delete_file":
                self.memory_manager.log_script_action(
                    filename=function_args.get("filename", "unknown"),
                    action="deleted",
                    details=str(tool_result),
                )

            elif function_name == "read_file":
                self.memory_manager.log_script_action(
                    filename=function_args.get("filename", "unknown"),
                    action="read",
                    details="File inspected by agent.",
                )

        except Exception as e:
            print(f"DEBUG MEMORY LOG ERROR: {str(e)}")

    def _log_chat(self, user_message: str, agent_response: str):
        """
        Save chat exchanges to memory.
        """
        if not self.memory_manager:
            return

        try:
            self.memory_manager.log_chat(user_message, agent_response)

        except Exception as e:
            print(f"DEBUG CHAT MEMORY LOG ERROR: {str(e)}")