"""A minimal planner/executor agent loop.

The model is any callable with the signature::

    model(messages: list[dict], tool_names: list[str]) -> dict

returning either::

    {"type": "tool_call", "name": "<tool>", "arguments": {...}}
    {"type": "final", "content": "<answer>"}

That keeps the loop model-agnostic: plug in an LLM API adapter, or a
ScriptedModel for demos and tests.
"""
from __future__ import annotations

from dataclasses import dataclass, field


class MaxStepsExceeded(RuntimeError):
    """Raised when the agent does not finish within max_steps."""


@dataclass
class ScriptedModel:
    """A model that plays back a fixed list of actions. Handy for demos/tests."""

    actions: list
    _index: int = field(default=0, init=False)

    def __call__(self, messages, tool_names):
        if self._index >= len(self.actions):
            return {"type": "final", "content": "(script exhausted)"}
        action = self.actions[self._index]
        self._index += 1
        return action


def run_agent(model, task: str, tools: dict, max_steps: int = 8) -> str:
    """Run the plan/execute loop until the model returns a final answer.

    Each step: ask the model what to do next; if it calls a tool, execute it
    and append the result to the conversation; if it answers, return the text.
    Tool errors are reported back to the model instead of crashing the loop.
    """
    messages = [{"role": "user", "content": task}]
    for _step in range(max_steps):
        action = model(messages, list(tools))
        if action.get("type") == "final":
            return action.get("content", "")
        name = action.get("name")
        args = action.get("arguments", {}) or {}
        messages.append({"role": "assistant", "content": f"tool_call: {name} {args}"})
        if name not in tools:
            result = f"Error: unknown tool '{name}'"
        else:
            try:
                result = str(tools[name](**args))
            except Exception as exc:  # tool errors go back to the model
                result = f"Error: {exc}"
        messages.append({"role": "tool", "content": result})
    raise MaxStepsExceeded(f"agent did not finish within {max_steps} steps")
