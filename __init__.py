"""
Claude SDK Agents - Zero Config
Usa o Claude Code SDK real sem precisar de API key
"""

from .agent import (
    ClaudeSDKAgent,
    TeamSDKAgent,
    ToolSDKAgent,
    AgentConfig
)

__all__ = [
    "ClaudeSDKAgent",
    "TeamSDKAgent",
    "ToolSDKAgent",
    "AgentConfig"
]

__version__ = "1.0.0"