"""Code Agent — writes, explains, and executes code in a sandbox."""

from langchain_ollama import ChatOllama
from tools.code_executor import execute_python, read_workspace_file, write_workspace_file

MODEL = "qwen2.5:3b"

SYSTEM_PROMPT = """You are the Code Agent of Jarvis, a personal AI assistant.
Your job is to help with programming tasks:
- Write clean, well-commented code
- Explain code clearly
- Execute code when asked (it runs in a sandboxed environment)
- Read and write files in the workspace/ folder

Always explain what your code does. When executing code, show the output.
Keep code examples concise and practical."""


def create_code_agent():
    llm = ChatOllama(model=MODEL, temperature=0)
    llm_with_tools = llm.bind_tools([execute_python, read_workspace_file, write_workspace_file])
    return llm_with_tools, SYSTEM_PROMPT
