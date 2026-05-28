import json
import os
import shlex
import signal
import subprocess
from collections import defaultdict
from pathlib import Path

import psutil


class ProcessManager:
    def list_processes(self, limit: int = 25) -> str:
        """
        List running processes individually.
        """
        try:
            limit = int(limit)
            processes = []

            for proc in psutil.process_iter(
                ["pid", "name", "username", "status", "cpu_percent", "memory_percent", "exe"]
            ):
                try:
                    info = proc.info

                    processes.append(
                        {
                            "pid": info.get("pid"),
                            "name": info.get("name"),
                            "username": info.get("username"),
                            "status": info.get("status"),
                            "cpu_percent": info.get("cpu_percent"),
                            "memory_percent": round(info.get("memory_percent") or 0, 2),
                            "exe": info.get("exe"),
                        }
                    )

                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue

            processes = sorted(
                processes,
                key=lambda item: item.get("memory_percent", 0),
                reverse=True,
            )

            return json.dumps(processes[:limit], indent=2)

        except Exception as e:
            return f"Error listing processes: {str(e)}"

    def list_grouped_processes(self, limit: int = 25) -> str:
        """
        Group running processes by executable path.
        """
        try:
            limit = int(limit)
            grouped = defaultdict(
                lambda: {
                    "process_count": 0,
                    "pids": [],
                    "names": set(),
                    "users": set(),
                    "total_memory_percent": 0.0,
                    "exe": None,
                    "folder": None,
                }
            )

            for proc in psutil.process_iter(
                ["pid", "name", "username", "memory_percent", "exe"]
            ):
                try:
                    info = proc.info
                    exe = info.get("exe")

                    if exe:
                        group_key = exe
                        folder = str(Path(exe).parent)
                    else:
                        group_key = f"unknown::{info.get('name')}"
                        folder = "Unknown / access denied"

                    group = grouped[group_key]
                    group["process_count"] += 1
                    group["pids"].append(info.get("pid"))

                    if info.get("name"):
                        group["names"].add(info.get("name"))

                    if info.get("username"):
                        group["users"].add(info.get("username"))

                    group["total_memory_percent"] += info.get("memory_percent") or 0
                    group["exe"] = exe or "Unknown / access denied"
                    group["folder"] = folder

                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue

            results = []

            for group in grouped.values():
                results.append(
                    {
                        "process_count": group["process_count"],
                        "names": sorted(list(group["names"])),
                        "pids": group["pids"][:10],
                        "users": sorted(list(group["users"])),
                        "total_memory_percent": round(group["total_memory_percent"], 2),
                        "folder": group["folder"],
                        "exe": group["exe"],
                    }
                )

            results = sorted(
                results,
                key=lambda item: item["total_memory_percent"],
                reverse=True,
            )

            return json.dumps(results[:limit], indent=2)

        except Exception as e:
            return f"Error grouping processes: {str(e)}"

    def find_process(self, name: str) -> str:
        """
        Search running processes by name.
        """
        try:
            matches = []

            for proc in psutil.process_iter(
                ["pid", "name", "username", "status", "cpu_percent", "memory_percent", "exe"]
            ):
                try:
                    info = proc.info
                    proc_name = info.get("name") or ""

                    if name.lower() in proc_name.lower():
                        matches.append(
                            {
                                "pid": info.get("pid"),
                                "name": info.get("name"),
                                "username": info.get("username"),
                                "status": info.get("status"),
                                "cpu_percent": info.get("cpu_percent"),
                                "memory_percent": round(
                                    info.get("memory_percent") or 0, 2
                                ),
                                "exe": info.get("exe"),
                            }
                        )

                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue

            return json.dumps(matches, indent=2)

        except Exception as e:
            return f"Error finding process: {str(e)}"
    
    def _confirm_yes_no(self, question: str) -> bool:
        """
        Ask the user for simple terminal confirmation.
        """
        print("\nCONFIRMATION REQUIRED")
        print(question)
        answer = input("Type yes to continue, or no to cancel: ").strip().lower()

        return answer == "yes"
    
    def find_process(self, name: str) -> str:
        """
        Find running processes by name, executable path, or command line.
        """
        try:
            matches = []

            for proc in psutil.process_iter(
                [
                    "pid",
                    "name",
                    "username",
                    "status",
                    "cpu_percent",
                    "memory_percent",
                    "exe",
                    "cmdline",
                ]
            ):
                try:
                    info = proc.info

                    proc_name = info.get("name") or ""
                    exe = info.get("exe") or ""
                    cmdline = " ".join(info.get("cmdline") or [])

                    search_text = f"{proc_name} {exe} {cmdline}".lower()

                    if name.lower() in search_text:
                        matches.append(
                            {
                                "pid": info.get("pid"),
                                "name": proc_name,
                                "username": info.get("username"),
                                "status": info.get("status"),
                                "cpu_percent": info.get("cpu_percent"),
                                "memory_percent": round(
                                    info.get("memory_percent") or 0, 2
                                ),
                                "exe": exe,
                                "cmdline": cmdline,
                            }
                        )

                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue

            if not matches:
                return f"No running process found matching: {os.name}"

            matches = sorted(
                matches,
                key=lambda item: item.get("memory_percent", 0),
                reverse=True,
            )

            return json.dumps(matches, indent=2)

        except Exception as e:
            return f"Error finding process: {str(e)}"

    def kill_process(self, pid: int, force: bool = False, use_sudo: bool = False) -> str:
        """
        Terminate or force kill a process by PID.
        Requires simple terminal confirmation.
        """
        try:
            pid = int(pid)
            force = bool(force)

            current_pid = os.getpid()
            parent_pid = os.getppid()

            if pid <= 1:
                return "Refusing to kill PID 1 or invalid system PID."

            if pid in [current_pid, parent_pid]:
                return "Refusing to kill the agent process or its parent process."

            if not psutil.pid_exists(pid):
                return f"No process found with PID {pid}."

            proc = psutil.Process(pid)

            process_name = proc.name()
            process_username = proc.username()

            try:
                process_exe = proc.exe()
            except Exception:
                process_exe = "Unknown / access denied"

            action = "force kill" if force else "terminate"

            question = (
                f"Are you sure you want to {action} this process?\n"
                f"PID: {pid}\n"
                f"Name: {process_name}\n"
                f"User: {process_username}\n"
                f"Path: {process_exe}"
            )

            if not self._confirm_yes_no(question):
                return "Cancelled. Process was not killed."

            if force:
                proc.kill()
                return f"Successfully force killed PID {pid} ({process_name})."

            proc.terminate()
            return f"Successfully terminated PID {pid} ({process_name})."

        except psutil.AccessDenied:
            return "Access denied. You do not have permission to kill this process."

        except psutil.NoSuchProcess:
            return f"No process found with PID {pid}."

        except Exception as e:
            return f"Error killing process: {str(e)}"

    def start_process(self, command: str, use_sudo: bool = False) -> str:
        """
        Start a process from a command.
        Requires simple terminal confirmation.
        Does not support sudo.
        """
        try:
            blocked_commands = {
                "rm",
                "rmdir",
                "mkfs",
                "dd",
                "shutdown",
                "reboot",
                "poweroff",
                "halt",
                "kill",
                "pkill",
                "killall",
                "userdel",
                "passwd",
                "chown",
                "chmod",
                "sudo",
                "su",
            }

            blocked_tokens = {
                ">",
                ">>",
                "<",
                "|",
                ";",
                "&&",
                "||",
                "`",
                "$(",
            }

            if any(token in command for token in blocked_tokens):
                return "Blocked: shell operators are not allowed."

            args = shlex.split(command)

            if not args:
                return "No command provided."

            base_command = Path(args[0]).name

            if base_command in blocked_commands:
                return f"Blocked: '{base_command}' is not allowed through start_process."

            question = f"Are you sure you want to start this process?\nCommand: {command}"

            if not self._confirm_yes_no(question):
                return "Cancelled. Process was not started."

            proc = subprocess.Popen(
                args,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )

            return json.dumps(
                {
                    "message": "Process started.",
                    "pid": proc.pid,
                    "command": command,
                },
                indent=2,
            )

        except FileNotFoundError:
            return "Command not found. Check the executable name or full path."

        except Exception as e:
            return f"Error starting process: {str(e)}"


def get_process_tool_schemas():
    return [
        {
            "type": "function",
            "function": {
                "name": "list_processes",
                "description": "List running processes individually",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "limit": {
                            "type": "integer",
                            "description": "Maximum number of processes to return",
                        }
                    },
                    "required": [],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "list_grouped_processes",
                "description": "Group running processes by executable path or source folder",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "limit": {
                            "type": "integer",
                            "description": "Maximum number of grouped process entries to return",
                        }
                    },
                    "required": [],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "find_process",
                "description": "Find running processes by name, executable path, or command line",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "Process name, executable path, or command line text to search for",
                        }
                    },
                    "required": ["name"],
                },
            },
        },
         {
            "type": "function",
            "function": {
                "name": "kill_process",
                "description": (
                    "Terminate or force kill a process by PID. "
                    "Requires terminal yes/no confirmation."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "pid": {
                            "type": "integer",
                            "description": "PID of the process to terminate",
                        },
                        "force": {
                            "type": "boolean",
                            "description": "Use force kill instead of normal terminate",
                        },
                    },
                    "required": ["pid"],
                },
            },
        },
         {
            "type": "function",
            "function": {
                "name": "start_process",
                "description": (
                    "Start a process from a command. "
                    "Requires terminal yes/no confirmation. "
                    "Does not support sudo."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "command": {
                            "type": "string",
                            "description": "Command to start, for example: gedit or python3 script.py",
                        }
                    },
                    "required": ["command"],
                },
            },
        },
    ]