"""Example task: the agent reads a note file, does a calculation, answers.

Uses ScriptedModel so it runs offline with no API key. Replace ScriptedModel
with an adapter around any chat API to drive the same loop with a real LLM.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent import ScriptedModel, make_tools, run_agent  # noqa: E402


def main() -> None:
    with tempfile.TemporaryDirectory() as workdir:
        with open(os.path.join(workdir, "note.txt"), "w", encoding="utf-8") as fh:
            fh.write("Team lunch budget: 4 people, 18 dollars each.\n")

        model = ScriptedModel([
            {"type": "tool_call", "name": "read_file", "arguments": {"path": "note.txt"}},
            {"type": "tool_call", "name": "calculator", "arguments": {"expression": "4 * 18"}},
            {"type": "final", "content": "The note lists 4 people at $18 each, so the total lunch budget is $72."},
        ])
        answer = run_agent(
            model,
            task="Read note.txt and tell me the total lunch budget.",
            tools=make_tools(workdir),
        )
        print(answer)


if __name__ == "__main__":
    main()
