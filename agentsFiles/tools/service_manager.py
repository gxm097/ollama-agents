import json
import subprocess


class ServiceManager:
    def _confirm_yes_no(self, question: str) -> bool:
        print("\nCONFIRMATION REQUIRED")
        print(question)
        answer = input("Type yes to continue, or no to cancel: ").strip().lower()
        return answer == "yes"

    def service_status(self, service_name: str) -> str:
        """
        Check the status of a systemd service.
        """
        try:
            result = subprocess.run(
                ["systemctl", "status", service_name, "--no-pager"],
                text=True,
                capture_output=True,
            )

            output = result.stdout or result.stderr
            return output[:5000]

        except Exception as e:
            return f"Error checking service status: {str(e)}"

    def start_service(self, service_name: str) -> str:
        """
        Start a systemd service.
        Requires terminal confirmation.
        """
        try:
            allowed_services = {
                "ssh",
                "ssh.service",
                "ssh.socket",
                "ollama",
                "ollama.service",
            }

            if service_name not in allowed_services:
                return f"Blocked: service '{service_name}' is not in the allowed service list."

            question = f"Are you sure you want to start this service?\nService: {service_name}"

            if not self._confirm_yes_no(question):
                return "Cancelled. Service was not started."

            result = subprocess.run(
                ["sudo", "systemctl", "start", service_name],
                text=True,
                capture_output=True,
            )

            if result.returncode != 0:
                return f"Error starting service: {result.stderr.strip()}"

            return f"Successfully started service: {service_name}"

        except Exception as e:
            return f"Error starting service: {str(e)}"

    def stop_service(self, service_name: str) -> str:
        """
        Stop a systemd service.
        Requires terminal confirmation.
        """
        try:
            allowed_services = {
                "ssh",
                "ssh.service",
                "ssh.socket",
                "ollama",
                "ollama.service",
            }

            if service_name not in allowed_services:
                return f"Blocked: service '{service_name}' is not in the allowed service list."

            question = f"Are you sure you want to stop this service?\nService: {service_name}"

            if not self._confirm_yes_no(question):
                return "Cancelled. Service was not stopped."

            result = subprocess.run(
                ["sudo", "systemctl", "stop", service_name],
                text=True,
                capture_output=True,
            )

            if result.returncode != 0:
                return f"Error stopping service: {result.stderr.strip()}"

            return f"Successfully stopped service: {service_name}"

        except Exception as e:
            return f"Error stopping service: {str(e)}"
    
    def enable_service(self, service_name: str) -> str:
        """
        Enable a systemd service to start on boot.
        Requires terminal confirmation.
        """
        try:
            allowed_services = {
                "ssh",
                "ssh.service",
                "ssh.socket",
                "ollama",
                "ollama.service",
            }

            if service_name not in allowed_services:
                return f"Blocked: service '{service_name}' is not in the allowed service list."

            question = f"Are you sure you want to enable this service on boot?\nService: {service_name}"

            if not self._confirm_yes_no(question):
                return "Cancelled. Service was not enabled."

            result = subprocess.run(
                ["sudo", "systemctl", "enable", service_name],
                text=True,
                capture_output=True,
            )

            if result.returncode != 0:
                return f"Error enabling service: {result.stderr.strip()}"

            return f"Successfully enabled service on boot: {service_name}"

        except Exception as e:
            return f"Error enabling service: {str(e)}"
        
    def disable_service(self, service_name: str) -> str:
        """
        Disable a systemd service from starting on boot.
        Requires terminal confirmation.
        """
        try:
            allowed_services = {
                "ssh",
                "ssh.service",
                "ssh.socket",
                "ollama",
                "ollama.service",
            }

            if service_name not in allowed_services:
                return f"Blocked: service '{service_name}' is not in the allowed service list."

            question = f"Are you sure you want to disable this service on boot?\nService: {service_name}"

            if not self._confirm_yes_no(question):
                return "Cancelled. Service was not disabled."

            result = subprocess.run(
                ["sudo", "systemctl", "disable", service_name],
                text=True,
                capture_output=True,
            )

            if result.returncode != 0:
                return f"Error disabling service: {result.stderr.strip()}"

            return f"Successfully disabled service on boot: {service_name}"

        except Exception as e:
            return f"Error disabling service: {str(e)}"


def get_service_tool_schemas():
    return [
        {
            "type": "function",
            "function": {
                "name": "service_status",
                "description": "Check the status of an allowed systemd service",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "service_name": {
                            "type": "string",
                            "description": "Name of the service, for example ssh or ssh.socket",
                        }
                    },
                    "required": ["service_name"],
                },
            },

        },
        {
            "type": "function",
            "function": {
                "name": "start_service",
                "description": "Start an allowed systemd service using systemctl",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "service_name": {
                            "type": "string",
                            "description": "Name of the service, for example ssh or ssh.socket",
                        }
                    },
                    "required": ["service_name"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "stop_service",
                "description": "Stop an allowed systemd service using systemctl",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "service_name": {
                            "type": "string",
                            "description": "Name of the service, for example ssh, ssh.socket, or ollama",
                        }
                    },
                    "required": ["service_name"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "enable_service",
                "description": "Enable an allowed systemd service to start on boot",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "service_name": {
                            "type": "string",
                            "description": "Name of the service, for example ssh or ssh.socket",
                        }
                    },
                    "required": ["service_name"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "disable_service",
                "description": "Disable an allowed systemd service from starting on boot",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "service_name": {
                            "type": "string",
                            "description": "Name of the service, for example ssh or ssh.socket",
                        }
                    },
                    "required": ["service_name"],
                },
            },
        },
    ]