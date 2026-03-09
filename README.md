
# Personal AI

A fully local, multi-agent AI assistant powered by Ollama and LangGraph. Runs entirely on your machine — no API keys, no cloud, no data leaves your computer.

---

## Table of Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Tech Stack](#tech-stack)
- [Agents](#agents)

---

## Prerequisites

- [Python 3.12+](https://www.python.org/downloads/)
- [Ollama](https://ollama.com/) installed and running
- macOS / Linux

---

## Installation

```bash
# Clone the repo
git clone https://github.com/yourusername/personal-ai.git
cd personal-ai

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Pull the LLM model
ollama pull qwen2.5:3b
```

---

## Quick Start

```bash
./start.sh
```

- **Chat UI:** [http://localhost:8000](http://localhost:8000)
- **Traces:** [http://localhost:6006](http://localhost:6006)

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| LLM | [Ollama](https://ollama.com/) — qwen2.5:3b |
| Agent Framework | [LangGraph](https://github.com/langchain-ai/langgraph) + [LangChain](https://github.com/langchain-ai/langchain) |
| Server | [FastAPI](https://fastapi.tiangolo.com/) + WebSocket |
| Memory | [ChromaDB](https://www.trychroma.com/) |
| Search | [DuckDuckGo](https://pypi.org/project/duckduckgo-search/) |
| Observability | [Arize Phoenix](https://phoenix.arize.com/) |

---

## Agents

| Agent | Role |
|-------|------|
| **Orchestrator** | Routes messages to the right agent |
| **Research** | Web search via DuckDuckGo |
| **Code** | Writes and executes Python (sandboxed) |
| **System** | Time, date, weather |
| **Memory** | Stores and recalls facts (ChromaDB) |
