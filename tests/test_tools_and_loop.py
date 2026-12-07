"""Tests for the built-in tools and the agent loop (no network)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest  # noqa: E402
from agent import MaxStepsExceeded, ScriptedModel, calculator, make_tools, run_agent  # noqa: E402


def test_calculator_basic():
    assert calculator("2 + 3 * 4") == "14"
    assert calculator("(10 - 4) / 2") == "3.0"
    assert calculator("-5 + 2") == "-3"


def test_calculator_rejects_code():
    with pytest.raises((ValueError, SyntaxError)):
        calculator("__import__('os').system('echo hi')")
    with pytest.raises((ValueError, SyntaxError)):
        calculator("open('secret.txt').read()")


def test_read_file_inside_workdir(tmp_path):
    (tmp_path / "hello.txt").write_text("hello agent", encoding="utf-8")
    tools = make_tools(tmp_path)
    assert tools["read_file"](path="hello.txt") == "hello agent"


def test_read_file_sandbox_escape_blocked(tmp_path):
    tools = make_tools(tmp_path)
    with pytest.raises(ValueError):
        tools["read_file"](path="../outside.txt")


def test_agent_loop_completes(tmp_path):
    (tmp_path / "n.txt").write_text("42", encoding="utf-8")
    model = ScriptedModel([
        {"type": "tool_call", "name": "read_file", "arguments": {"path": "n.txt"}},
        {"type": "final", "content": "The number is 42."},
    ])
    assert run_agent(model, "read n.txt", make_tools(tmp_path)) == "The number is 42."


def test_agent_loop_unknown_tool_recovers():
    model = ScriptedModel([
        {"type": "tool_call", "name": "nope", "arguments": {}},
        {"type": "final", "content": "recovered"},
    ])
    assert run_agent(model, "task", make_tools(".")) == "recovered"


def test_agent_loop_max_steps_guard():
    model = ScriptedModel([
        {"type": "tool_call", "name": "calculator", "arguments": {"expression": "1+1"}},
    ] * 10)
    with pytest.raises(MaxStepsExceeded):
        run_agent(model, "loop forever", make_tools("."), max_steps=3)
