import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class AgentConfig:
    """
    Configuration settings for AI agents.
    """

    model_name: str = "qwen2.5-coder:7b"
    temperature: float = 0.7
    max_tokens: Optional[int] = None

    tool_timeout: int = 30
    max_tool_calls: int = 10

    enable_caching: bool = True
    cache_size: int = 1000
    parallel_tools: bool = False

    log_level: str = "INFO"
    log_file: str = "agent.log"

    @classmethod
    def from_env(cls) -> "AgentConfig":
        """
        Load configuration from environment variables.
        """
        return cls(
            model_name=os.getenv("AGENT_MODEL", "llama3.1"),
            temperature=float(os.getenv("AGENT_TEMPERATURE", "0.7")),
            tool_timeout=int(os.getenv("TOOL_TIMEOUT", "30")),
            max_tool_calls=int(os.getenv("MAX_TOOL_CALLS", "10")),
            enable_caching=os.getenv("ENABLE_CACHING", "true").lower() == "true",
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )
