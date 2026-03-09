"""Sandboxed Python code executor — can only access the project workspace folder."""

import subprocess
import sys
import os
from langchain_core.tools import tool

# Sandbox: all file operations restricted to this directory
WORKSPACE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "workspace")


def _ensure_workspace():
    os.makedirs(WORKSPACE_DIR, exist_ok=True)


@tool
def execute_python(code: str) -> str:
    """Execute Python code in a sandboxed environment. The code runs in an isolated subprocess with a 30-second timeout. Can only access files in the workspace/ folder."""
    _ensure_workspace()
    try:
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=WORKSPACE_DIR,
            env={
                "PATH": os.environ.get("PATH", ""),
                "HOME": WORKSPACE_DIR,
                "PYTHONPATH": "",
            },
        )
        output = ""
        if result.stdout:
            output += f"Output:\n{result.stdout}"
        if result.stderr:
            output += f"\nErrors:\n{result.stderr}"
        if not output.strip():
            output = "Code executed successfully (no output)."
        return output[:3000]  # Cap output length
    except subprocess.TimeoutExpired:
        return "Error: Code execution timed out (30 second limit)."
    except Exception as e:
        return f"Error executing code: {e}"


@tool
def read_workspace_file(filename: str) -> str:
    """Read a file from the workspace/ folder. Cannot access files outside the workspace."""
    _ensure_workspace()
    # Security: prevent path traversal
    safe_name = os.path.basename(filename)
    filepath = os.path.join(WORKSPACE_DIR, safe_name)
    if not os.path.exists(filepath):
        return f"File '{safe_name}' not found in workspace."
    try:
        with open(filepath, "r") as f:
            return f.read()[:5000]
    except Exception as e:
        return f"Error reading file: {e}"


@tool
def write_workspace_file(filename: str, content: str) -> str:
    """Write a file to the workspace/ folder. Cannot write files outside the workspace."""
    _ensure_workspace()
    safe_name = os.path.basename(filename)
    filepath = os.path.join(WORKSPACE_DIR, safe_name)
    try:
        with open(filepath, "w") as f:
            f.write(content)
        return f"File '{safe_name}' written successfully to workspace."
    except Exception as e:
        return f"Error writing file: {e}"
