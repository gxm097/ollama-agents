import json
from pathlib import Path


class FileManager:
    def __init__(self, base_path: str = "./workspace"):
        """
        Initialize file manager with a base working directory.
        """
        self.base_path = Path(base_path).resolve()
        self.base_path.mkdir(exist_ok=True)

    def _safe_path(self, filename: str) -> Path:
        """
        Prevent the agent from accessing files outside the workspace.
        """
        file_path = (self.base_path / filename).resolve()

        if not str(file_path).startswith(str(self.base_path)):
            raise ValueError("Access denied: file path is outside the workspace.")

        return file_path

    def read_file(self, filename: str) -> str:
        """
        Read contents of a file.
        """
        try:
            file_path = self._safe_path(filename)

            if not file_path.exists():
                return f"File not found: {filename}"

            return file_path.read_text(encoding="utf-8")

        except Exception as e:
            return f"Error reading file: {str(e)}"

    def write_file(self, filename: str, content: str) -> str:
        """
        Write content to a file.
        """
        try:
            file_path = self._safe_path(filename)
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(content, encoding="utf-8")

            return f"Successfully wrote to {filename}"

        except Exception as e:
            return f"Error writing file: {str(e)}"
    
    def delete_file(self, filename: str) -> str:
        """
        Delete a file from the workspace.
        """
        try:
            file_path = self._safe_path(filename)

            if not file_path.exists():
                return f"File not found: {filename}"

            if not file_path.is_file():
                return f"Cannot delete because this is not a file: {filename}"

            file_path.unlink()
            return f"Successfully deleted {filename}"

        except Exception as e:
            return f"Error deleting file: {str(e)}"

    def replace_in_file(self, filename: str, old_text: str, new_text: str) -> str:
        """
        Replace text inside an existing file.
        """
        try:
            file_path = self._safe_path(filename)

            if not file_path.exists():
                return f"File not found: {filename}"

            content = file_path.read_text(encoding="utf-8")

            if old_text not in content:
                return f"Text not found in {filename}: {old_text}"

            updated_content = content.replace(old_text, new_text)
            file_path.write_text(updated_content, encoding="utf-8")

            return f"Successfully updated {filename}"

        except Exception as e:
            return f"Error updating file: {str(e)}"

    def list_files(self) -> str:
        """
        List all files in the workspace.
        """
        try:
            files = []

            for file_path in self.base_path.iterdir():
                if file_path.is_file():
                    files.append(
                        {
                            "name": file_path.name,
                            "size": file_path.stat().st_size,
                            "modified": file_path.stat().st_mtime,
                        }
                    )

            return json.dumps(files, indent=2)

        except Exception as e:
            return f"Error listing files: {str(e)}"


def get_file_tool_schemas():
    return [
        {
            "type": "function",
            "function": {
                "name": "read_file",
                "description": "Read the contents of a file from the workspace",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "filename": {
                            "type": "string",
                            "description": "Name of the file to read",
                        }
                    },
                    "required": ["filename"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "write_file",
                "description": "Write content to a file in the workspace",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "filename": {
                            "type": "string",
                            "description": "Name of the file to write",
                        },
                        "content": {
                            "type": "string",
                            "description": "Content to write to the file",
                        },
                    },
                    "required": ["filename", "content"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "list_files",
                "description": "List all files in the workspace directory",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": [],
                },
            },
        },
         {
            "type": "function",
            "function": {
                "name": "delete_file",
                "description": "Delete a file from the workspace directory",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "filename": {
                            "type": "string",
                            "description": "Name of the file to delete",
                        }
                    },
                    "required": ["filename"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "replace_in_file",
                "description": "Replace specific text inside an existing file in the workspace",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "filename": {
                            "type": "string",
                            "description": "Name of the file to modify",
                        },
                        "old_text": {
                            "type": "string",
                            "description": "The exact text to find and replace",
                        },
                        "new_text": {
                            "type": "string",
                            "description": "The new text to replace the old text with",
                        },
                    },
                    "required": ["filename", "old_text", "new_text"],
                },
            },
        },
    ]
