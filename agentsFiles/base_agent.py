import json
import ollama
from typing import Dict, Callable


class BaseAgent:
    def __init__(self, model_name: str = "llama3.1"):
        self.model_name = model_name
        self.tools = {}
        self.tool_schemas = []

    def register_tool(self, schema: Dict, function: Callable):
        tool_name = schema["function"]["name"]
        self.tools[tool_name] = function
        self.tool_schemas.append(schema)

    def chat(self, message: str) -> str:
        try:
            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a local AI agent with file and system-inspection tools. "
                        "When the user asks you to create, write, save, or update a file, use the correct file tool. "
                        "Use write_file to create or fully overwrite a file. "
                        "Use replace_in_file when the user wants to change specific text inside an existing file. "
                        "Use delete_file when the user asks to remove or delete a file. "
                        "Use read_file when the user asks to read a file. "
                        "Use list_files when the user asks to list files. "
                        "Use list_processes when the user asks what processes are running. "
                        "Use list_grouped_processes when the user asks to group processes by source, location, executable, folder, or app. "
                        "Use find_process when the user asks whether a specific process is running. "
                        "Use kill_process only when the user clearly asks to terminate or kill a process. "
                        "Use kill_process only when the user clearly asks to terminate or kill a process. "
                        "Prefer force=false first unless the user specifically asks to force kill. "
                        "Use start_process only for normal user-level processes like sleep, python scripts, editors, or apps. "
                        "Do not use start_process for system services. "
                        "Use service_status when the user asks whether a service is running. "
                        "Use start_service when the user asks to start a system service like SSH or Ollama. "
                        "Use enable_service when the user asks to make a service start on boot. "
                        "For SSH server, use the service name ssh or ssh.socket, not the command ssh. "
                        "These tools do not support sudo. If permission is denied, tell the user they need to run the agent with proper permissions or handle the process manually. "
                        "Use create_tool_file when the user asks for a new capability that no current tool can perform. "
                        "Only create new tools inside agents/tools/custom. "
                        "Newly created tools are not active immediately. Tell the user to review the tool and restart/register it. "
                        "Use update_tool_file when the user asks to modify a custom tool file. "
                        "Do not create tools that delete system files, steal data, bypass passwords, hide activity, or run arbitrary shell commands. "
                        "Do not merely describe actions. Actually call the correct tool."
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

            if not tool_calls:
                return (
                    "The model answered without using a tool. "
                    "Try wording it like: 'Use the write_file tool to create notes.txt with this content: hello'.\n\n"
                    f"Model response: {assistant_message.get('content', '')}"
                )

            for tool_call in tool_calls:
                function_name = tool_call["function"]["name"]
                raw_args = tool_call["function"].get("arguments", {})

                print(f"\nDEBUG: Tool requested: {function_name}")
                print(f"DEBUG: Raw arguments: {raw_args}\n")

                if isinstance(raw_args, str):
                    function_args = json.loads(raw_args)
                else:
                    function_args = raw_args

                if function_name not in self.tools:
                    tool_result = f"Error: Tool '{function_name}' is not registered."
                else:
                    tool_result = self.tools[function_name](**function_args)

                print(f"DEBUG: Tool result: {tool_result}\n")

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

            return final_response["message"].get("content", "")

        except Exception as e:
            return f"Error processing request: {str(e)}"
