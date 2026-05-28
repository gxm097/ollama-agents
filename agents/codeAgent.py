from agentsFiles.codeBase import Code_Base
from agentsFiles.tools.file_manager import FileManager, get_file_tool_schemas
from agentsFiles.tools.memory_manager import MemoryManager, get_memory_tool_schemas


def create_code_agent():
    """
    Create an AI coding agent with file management capabilities.
    """
    memory_manager = MemoryManager()
    agent = Code_Base(model_name="qwen2.5-coder:7b", memory_manager=memory_manager)
    file_manager = FileManager(base_path="/home/gavin/Projects/ollama-agents/workspace")

    schemas = get_file_tool_schemas()

    agent.register_tool(schemas[0], file_manager.read_file)
    agent.register_tool(schemas[1], file_manager.write_file)
    agent.register_tool(schemas[2], file_manager.list_files)
    agent.register_tool(schemas[3], file_manager.delete_file)
    agent.register_tool(schemas[4], file_manager.replace_in_file)
    
    memory_schemas = get_memory_tool_schemas()

    agent.register_tool(memory_schemas[0], memory_manager.save_project_note)
    agent.register_tool(memory_schemas[1], memory_manager.search_memory)
    agent.register_tool(memory_schemas[2], memory_manager.list_script_history)

    return agent


def main():
    agent = create_code_agent()

    print("Coding Agent Ready!")
    print("Example:")
    print("- Create a Python script called hello.py that prints Hello World")
    print("- Read hello.py and explain what it does")
    print("- Change Hello World to Hello Gavin in hello.py")
    print("Type 'quit' to exit\n")

    while True:
        print("+++++++++++++++++++++++++++\n")
        user_input = input("You: ").strip()

        if user_input.lower() == "quit":
            break

        response = agent.chat(user_input)
        print(f"Agent: {response}\n")


if __name__ == "__main__":
    main()