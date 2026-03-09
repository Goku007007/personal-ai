"""DuckDuckGo search tool — free, no API key needed."""

from duckduckgo_search import DDGS
from langchain_core.tools import tool


@tool
def web_search(query: str) -> str:
    """Search the web using DuckDuckGo. Use this for current events, facts, or anything requiring up-to-date information."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
        if not results:
            return "No results found."
        output = []
        for r in results:
            output.append(f"**{r['title']}**\n{r['body']}\nSource: {r['href']}\n")
        return "\n---\n".join(output)
    except Exception as e:
        return f"Search failed: {e}"
