from agents.base_agent import BaseAgent
from agents.tools.file_manager import FileManager, get_file_tool_schemas
from agents.tools.web_scraper import WebScraper, get_web_tool_schemas


class AdvancedAgent(BaseAgent):
    def __init__(self, model_name: str = "llama3.1"):
        """
        Initialize advanced agent with multiple tool capabilities.
        """
        super().__init__(model_name)

        self.file_manager = FileManager()
        self.web_scraper = WebScraper()

        self._register_all_tools()

    def _register_all_tools(self):
        """
        Register all available tools with the agent.
        """
        file_schemas = get_file_tool_schemas()
        self.register_tool(file_schemas[0], self.file_manager.read_file)
        self.register_tool(file_schemas[1], self.file_manager.write_file)
        self.register_tool(file_schemas[2], self.file_manager.list_files)

        web_schemas = get_web_tool_schemas()
        self.register_tool(web_schemas[0], self.web_scraper.extract_text)
        self.register_tool(web_schemas[1], self.web_scraper.extract_links)

    def get_capabilities(self) -> str:
        capabilities = [
            "File Management:",
            "  - Read files from workspace",
            "  - Write content to files",
            "  - List all workspace files",
            "",
            "Web Scraping:",
            "  - Extract text from webpages",
            "  - Extract links from webpages",
            "  - Support CSS selectors",
        ]

        return "\n".join(capabilities)


def main():
    agent = AdvancedAgent()

    print("Advanced AI Agent Ready!")
    print("\nCapabilities:")
    print(agent.get_capabilities())
    print("\nExample commands:")
    print("- Scrape text from https://example.com and save it to example.txt")
    print("- Extract all links from https://python.org")
    print("- Read my todo.txt file and help me prioritize tasks")
    print("Type 'quit' to exit\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() == "quit":
            break

        response = agent.chat(user_input)
        print(f"Agent: {response}\n")


if __name__ == "__main__":
    main()
