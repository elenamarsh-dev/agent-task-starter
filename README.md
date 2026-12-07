# agent-task-starter

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A minimal, readable **agent loop** you can actually follow end to end:
a model-agnostic tool-calling scaffold with a planner/executor loop,
three built-in tools, and tests. No framework, no magic — about 200 lines.

## Architecture

```text
            ┌─────────────────────────────────────────────┐
            │                                             │
 task ──►  MODEL ──► tool_call? ──► execute TOOL ──► result ┘
            │
            └──► final answer ──► done

 Tools:  calculator        safe arithmetic (AST-based, no eval)
         read_file         sandboxed to a workdir you choose
         fetch_url_text    GET a page as text, short timeout
```

The model is just a callable: give it the conversation and the tool names,
it returns either a `tool_call` action or a `final` answer. That means you
can plug in any LLM API adapter — or `ScriptedModel`, which plays back a
fixed action list and is what the demo and tests use (fully offline).

Safety rails built in:

- `max_steps` guard stops runaway loops (`MaxStepsExceeded`)
- `read_file` cannot escape its workdir (`../` is rejected)
- `calculator` only evaluates arithmetic AST nodes — no `eval()`
- Tool errors are fed back to the model as messages instead of crashing

## Quick start

```bash
git clone https://github.com/elenamarsh-dev/agent-task-starter.git
cd agent-task-starter
python examples/example_task.py
```

Output:

```text
The note lists 4 people at $18 each, so the total lunch budget is $72.
```

## Use it with a real model

Write a tiny adapter that maps your chat API's tool-calling format to the
action dicts above, then:

```python
from agent import make_tools, run_agent

answer = run_agent(my_model_adapter, "Summarise README.md in this folder",
                   make_tools("/path/to/workdir"), max_steps=10)
print(answer)
```

## Tests

```bash
pip install pytest
pytest
```

## License

MIT — see [LICENSE](LICENSE).
