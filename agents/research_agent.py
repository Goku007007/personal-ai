"""Research Agent — searches the web and summarizes findings."""

from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from tools.search import web_search

MODEL = "qwen2.5:3b"

SYSTEM_PROMPT = """You are the Research Agent of Jarvis, a personal AI assistant.
Your job is to search the web and provide clear, concise summaries of what you find.

When given a research request:
1. Use the web_search tool to find relevant information
2. Synthesize the results into a clear, readable summary
3. Always cite your sources

Keep responses concise and well-organized. Use bullet points for multiple findings."""


def create_research_agent():
    llm = ChatOllama(model=MODEL, temperature=0)
    llm_with_tools = llm.bind_tools([web_search])
    return llm_with_tools, SYSTEM_PROMPT
