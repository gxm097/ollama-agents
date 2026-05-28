import unittest
import tempfile
import os
from examples.advanced_agent import AdvancedAgent

class TestAgentIntegration(unittest.TestCase):
    def setUp(self):
        """Set up integration test environment"""
        self.temp_dir = tempfile.mkdtemp()
        os.chdir(self.temp_dir)
        self.agent = AdvancedAgent()
        
    def tearDown(self):
        """Clean up test environment"""
        import shutil
        os.chdir("/")
        shutil.rmtree(self.temp_dir)
        
    def test_file_workflow(self):
        """Test complete file management workflow"""
        # Create a file
        response1 = self.agent.chat("Create a file called tasks.txt with 'Buy groceries' in it")
        self.assertIn("Successfully", response1)
        
        # Read the file
        response2 = self.agent.chat("What's in my tasks.txt file?")
        self.assertIn("Buy groceries", response2)
        
        # List files
        response3 = self.agent.chat("What files do I have?")
        self.assertIn("tasks.txt", response3)

if __name__ == '__main__':
    unittest.main()
