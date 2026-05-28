from agentsFiles.base_agent import BaseAgent
from agentsFiles.tools.file_manager import FileManager, get_file_tool_schemas
from agentsFiles.tools.process_manager import ProcessManager, get_process_tool_schemas
from agentsFiles.tools.service_manager import ServiceManager, get_service_tool_schemas
from agentsFiles.tools.tool_builder import ToolBuilder, get_tool_builder_schemas


def create_file_agent():
    """
    Create an AI agent with file management capabilities.
    """
    agent = BaseAgent(model_name="qwen2.5-coder:7b")
    file_manager = FileManager()
    process_manager = ProcessManager()
    service_manager = ServiceManager()
    tool_file_manager = FileManager(base_path=".")
    tool_builder = ToolBuilder(tool_file_manager)

    schemas = get_file_tool_schemas()

    agent.register_tool(schemas[0], file_manager.read_file)
    agent.register_tool(schemas[1], file_manager.write_file)
    agent.register_tool(schemas[2], file_manager.list_files)
    agent.register_tool(schemas[3], file_manager.delete_file)
    agent.register_tool(schemas[4], file_manager.replace_in_file)
    
    process_schemas = get_process_tool_schemas()
    
    agent.register_tool(process_schemas[0], process_manager.list_processes)
    agent.register_tool(process_schemas[1], process_manager.list_grouped_processes)
    agent.register_tool(process_schemas[2], process_manager.find_process)
    agent.register_tool(process_schemas[3], process_manager.kill_process)
    agent.register_tool(process_schemas[4], process_manager.start_process)

    service_schemas = get_service_tool_schemas()

    agent.register_tool(service_schemas[0], service_manager.service_status)
    agent.register_tool(service_schemas[1], service_manager.start_service)
    agent.register_tool(service_schemas[2], service_manager.stop_service)
    agent.register_tool(service_schemas[3], service_manager.enable_service)
    agent.register_tool(service_schemas[4], service_manager.disable_service)

    tool_builder_schemas = get_tool_builder_schemas()

    agent.register_tool(tool_builder_schemas[0], tool_builder.create_tool_file)
    agent.register_tool(tool_builder_schemas[1], tool_builder.update_tool_file)


    return agent


def main():
    agent = create_file_agent()

    print("File Management Agent Ready!")
    print("Try commands like:")
    print("- Create a file called notes.txt with my daily tasks")
    print("- Show me all files in the workspace")
    print("- Read the contents of notes.txt")
    print("Type 'quit' to exit\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() == "quit":
            break

        response = agent.chat(user_input)
        print(f"Agent: {response}\n")


if __name__ == "__main__":
    main()
