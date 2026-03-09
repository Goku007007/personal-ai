"""System Agent — time, date, weather. No shell access."""

from langchain_ollama import ChatOllama
from tools.system_tools import get_current_time, get_weather

MODEL = "qwen2.5:3b"

SYSTEM_PROMPT = """You are the System Agent of Jarvis, a personal AI assistant.
Your job is to provide system information:
- Current time and date
- Weather for any city

Use the available tools to get accurate information. Be concise and direct."""


def create_system_agent():
    llm = ChatOllama(model=MODEL, temperature=0)
    llm_with_tools = llm.bind_tools([get_current_time, get_weather])
    return llm_with_tools, SYSTEM_PROMPT
