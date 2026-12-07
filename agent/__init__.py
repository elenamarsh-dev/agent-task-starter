"""agent-task-starter: a minimal, readable agent loop with built-in tools."""
from .loop import MaxStepsExceeded, ScriptedModel, run_agent
from .tools import TOOL_DESCRIPTIONS, calculator, fetch_url_text, make_tools

__all__ = [
    "MaxStepsExceeded",
    "ScriptedModel",
    "run_agent",
    "TOOL_DESCRIPTIONS",
    "calculator",
    "fetch_url_text",
    "make_tools",
]
__version__ = "0.1.0"
