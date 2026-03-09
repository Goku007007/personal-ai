"""System tools — time, date, weather. No shell access."""

from datetime import datetime
import httpx
from langchain_core.tools import tool


@tool
def get_current_time() -> str:
    """Get the current date and time."""
    now = datetime.now()
    return now.strftime("It's %A, %B %d, %Y at %I:%M %p")


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city using wttr.in (free, no API key)."""
    try:
        response = httpx.get(
            f"https://wttr.in/{city}?format=3",
            timeout=10,
            follow_redirects=True,
        )
        if response.status_code == 200:
            return response.text.strip()
        return f"Couldn't get weather for '{city}'."
    except Exception as e:
        return f"Weather lookup failed: {e}"
