"""Built-in tools for the agent loop.

Each tool is a plain callable taking keyword arguments and returning a
string. Tool errors raise exceptions; the loop catches them and feeds the
message back to the model.
"""
from __future__ import annotations

import ast
import operator
import urllib.request
from pathlib import Path

_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}

MAX_RESULT_CHARS = 8000


def calculator(expression: str) -> str:
    """Evaluate a basic arithmetic expression safely (no eval()).

    Supports numbers, + - * / % **, parentheses and unary minus.
    """
    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
            return _BIN_OPS[type(node.op)](_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
            return _UNARY_OPS[type(node.op)](_eval(node.operand))
        raise ValueError(f"unsupported expression element: {type(node).__name__}")

    tree = ast.parse(expression, mode="eval")
    return str(_eval(tree))


def make_read_file(workdir):
    """Return a read_file tool sandboxed to ``workdir``."""
    root = Path(workdir).resolve()

    def read_file(path: str) -> str:
        target = (root / path).resolve()
        if target != root and root not in target.parents:
            raise ValueError(f"path escapes the workdir: {path}")
        if not target.is_file():
            raise ValueError(f"not a file: {path}")
        return target.read_text(encoding="utf-8", errors="ignore")[:MAX_RESULT_CHARS]

    return read_file


def fetch_url_text(url: str, timeout: float = 5.0) -> str:
    """Fetch a URL and return its raw text (truncated)."""
    req = urllib.request.Request(url, headers={"User-Agent": "agent-task-starter/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read(200_000)
    return raw.decode("utf-8", errors="ignore")[:MAX_RESULT_CHARS]


def make_tools(workdir) -> dict:
    """Build the default tool registry: {name: callable}."""
    return {
        "calculator": calculator,
        "read_file": make_read_file(workdir),
        "fetch_url_text": fetch_url_text,
    }


TOOL_DESCRIPTIONS = {
    "calculator": "calculator(expression: str) - evaluate basic arithmetic",
    "read_file": "read_file(path: str) - read a text file inside the workdir",
    "fetch_url_text": "fetch_url_text(url: str) - fetch a web page as text",
}
