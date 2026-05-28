import unittest
from unittest.mock import Mock, patch
from agents.base_agent import BaseAgent
from agents.tools.file_manager import FileManager

class TestBaseAgent(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures"""
        self.agent = BaseAgent("llama3.1")
        self.mock_tool = Mock(return_value="tool result")
        
    def test_tool_registration(self):
        """Test tool registration functionality"""
        schema = {
            "type": "function",
            "function": {
                "name": "test_tool",
                "description": "A test tool",
                "parameters": {"type": "object", "properties": {}}
            }
        }
        
        self.agent.register_tool(schema, self.mock_tool)
        
        self.assertIn("test_tool", self.agent.tools)
        self.assertEqual(len(self.agent.tool_schemas), 1)
        
    @patch('ollama.chat')
    def test_simple_chat(self, mock_ollama):
        """Test basic chat functionality without tool calls"""
        mock_ollama.return_value = {
            "message": {"content": "Hello, world!"}
        }
        
        response = self.agent.chat("Hello")
        
        self.assertEqual(response, "Hello, world!")
        mock_ollama.assert_called_once()
        
    @patch('ollama.chat')
    def test_tool_calling(self, mock_ollama):
        """Test agent tool calling functionality"""
        # Mock initial response with tool call
        mock_ollama.side_effect = [
            {
                "message": {
                    "tool_calls": [{
                        "function": {
                            "name": "test_tool",
                            "arguments": "{}"
                        }
                    }]
                }
            },
            {
                "message": {"content": "Tool executed successfully"}
            }
        ]
        
        # Register test tool
        schema = {
            "type": "function",
            "function": {
                "name": "test_tool",
                "description": "A test tool",
                "parameters": {"type": "object", "properties": {}}
            }
        }
        self.agent.register_tool(schema, self.mock_tool)
        
        response = self.agent.chat("Use the test tool")
        
        self.assertEqual(response, "Tool executed successfully")
        self.mock_tool.assert_called_once()

class TestFileManager(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures"""
        self.file_manager = FileManager("./test_workspace")
        
    def tearDown(self):
        """Clean up test files"""
        import shutil
        import os
        if os.path.exists("./test_workspace"):
            shutil.rmtree("./test_workspace")
            
    def test_file_operations(self):
        """Test basic file operations"""
        # Test write
        result = self.file_manager.write_file("test.txt", "Hello, world!")
        self.assertIn("Successfully", result)
        
        # Test read
        content = self.file_manager.read_file("test.txt")
        self.assertEqual(content, "Hello, world!")
        
        # Test list
        files = self.file_manager.list_files()
        self.assertIn("test.txt", files)

if __name__ == '__main__':
    unittest.main()
