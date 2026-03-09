"""Memory Agent — stores and recalls facts using ChromaDB."""

from langchain_ollama import ChatOllama
from tools.memory_tools import remember, recall

MODEL = "qwen2.5:3b"

SYSTEM_PROMPT = """You are the Memory Agent of Jarvis, a personal AI assistant.
Your job is to manage long-term memory:
- When the user says "remember..." or tells you a personal fact, store it using the remember tool
- When the user asks about something they previously told you, use the recall tool to search memory
- Be helpful in confirming what you've stored and retrieved

Always confirm when you've stored something. When recalling, present the information clearly."""


def create_memory_agent():
    llm = ChatOllama(model=MODEL, temperature=0)
    llm_with_tools = llm.bind_tools([remember, recall])
    return llm_with_tools, SYSTEM_PROMPT
