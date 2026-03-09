"""
Jarvis Orchestrator — LangGraph-based multi-agent router.

Routes user messages to the appropriate specialist agent:
- Research Agent: web search, current events, factual questions
- Code Agent: programming, code generation, debugging
- System Agent: time, date, weather
- Memory Agent: storing/recalling personal info
- General: casual chat, greetings, anything else
"""

from typing import TypedDict, Literal, Annotated
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from langgraph.graph import StateGraph, START, END
import json
import time

from agents.research_agent import create_research_agent
from agents.code_agent import create_code_agent
from agents.system_agent import create_system_agent
from agents.memory_agent import create_memory_agent

from tools.search import web_search
from tools.code_executor import execute_python, read_workspace_file, write_workspace_file
from tools.system_tools import get_current_time, get_weather
from tools.memory_tools import remember, recall

MODEL = "qwen2.5:3b"

# Map tool names to tool functions
TOOL_MAP = {
    "web_search": web_search,
    "execute_python": execute_python,
    "read_workspace_file": read_workspace_file,
    "write_workspace_file": write_workspace_file,
    "get_current_time": get_current_time,
    "get_weather": get_weather,
    "remember": remember,
    "recall": recall,
}


class JarvisState(TypedDict):
    """State that flows through the LangGraph."""
    user_message: str
    agent_type: str
    messages: list
    response: str
    agent_name: str
    time_taken: float


def classify_intent(state: JarvisState) -> JarvisState:
    """Classify the user's intent and route to the right agent."""
    llm = ChatOllama(model=MODEL, temperature=0)
    
    classification_prompt = f"""Classify this user message into exactly ONE category.
Reply with ONLY the category name, nothing else.

Categories:
- research: needs web search, current events, factual questions about the world
- code: programming, writing code, debugging, explaining code, file operations
- system: asking for time, date, or weather
- memory: user wants you to remember something, or is asking about something they told you before
- general: casual chat, greetings, opinions, advice, or anything else

User message: {state['user_message']}

Category:"""

    result = llm.invoke([HumanMessage(content=classification_prompt)])
    agent_type = result.content.strip().lower()
    
    # Normalize the classification
    valid_types = ["research", "code", "system", "memory", "general"]
    if agent_type not in valid_types:
        for vt in valid_types:
            if vt in agent_type:
                agent_type = vt
                break
        else:
            agent_type = "general"
    
    state["agent_type"] = agent_type
    return state


def route_to_agent(state: JarvisState) -> str:
    """Route to the appropriate agent based on classification."""
    return state["agent_type"]


def _run_agent_with_tools(llm_with_tools, system_prompt, user_message, agent_name):
    """Run an agent, handle tool calls, and return the final response."""
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_message),
    ]
    
    # First LLM call
    response = llm_with_tools.invoke(messages)
    messages.append(response)
    
    # Handle tool calls (up to 3 rounds)
    for _ in range(3):
        if not response.tool_calls:
            break
        
        for tool_call in response.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            
            if tool_name in TOOL_MAP:
                tool_result = TOOL_MAP[tool_name].invoke(tool_args)
            else:
                tool_result = f"Unknown tool: {tool_name}"
            
            messages.append(ToolMessage(
                content=str(tool_result),
                tool_call_id=tool_call["id"],
            ))
        
        response = llm_with_tools.invoke(messages)
        messages.append(response)
    
    return response.content, messages


def research_node(state: JarvisState) -> JarvisState:
    """Handle research queries."""
    start = time.time()
    llm, prompt = create_research_agent()
    response, messages = _run_agent_with_tools(llm, prompt, state["user_message"], "Research")
    state["response"] = response
    state["messages"] = messages
    state["agent_name"] = "Research Agent"
    state["time_taken"] = time.time() - start
    return state


def code_node(state: JarvisState) -> JarvisState:
    """Handle code-related queries."""
    start = time.time()
    llm, prompt = create_code_agent()
    response, messages = _run_agent_with_tools(llm, prompt, state["user_message"], "Code")
    state["response"] = response
    state["messages"] = messages
    state["agent_name"] = "Code Agent"
    state["time_taken"] = time.time() - start
    return state


def system_node(state: JarvisState) -> JarvisState:
    """Handle system queries (time, weather)."""
    start = time.time()
    llm, prompt = create_system_agent()
    response, messages = _run_agent_with_tools(llm, prompt, state["user_message"], "System")
    state["response"] = response
    state["messages"] = messages
    state["agent_name"] = "System Agent"
    state["time_taken"] = time.time() - start
    return state


def memory_node(state: JarvisState) -> JarvisState:
    """Handle memory queries."""
    start = time.time()
    llm, prompt = create_memory_agent()
    response, messages = _run_agent_with_tools(llm, prompt, state["user_message"], "Memory")
    state["response"] = response
    state["messages"] = messages
    state["agent_name"] = "Memory Agent"
    state["time_taken"] = time.time() - start
    return state


def general_node(state: JarvisState) -> JarvisState:
    """Handle general chat."""
    start = time.time()
    llm = ChatOllama(model=MODEL, temperature=0.7)
    
    system_prompt = """You are Jarvis, a personal AI assistant. You are helpful, witty, and concise.
You speak with confidence and a slight touch of personality, like the AI from Iron Man.
Keep responses clear and to the point. You can chat about anything."""
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=state["user_message"]),
    ]
    
    response = llm.invoke(messages)
    state["response"] = response.content
    state["messages"] = messages
    state["agent_name"] = "Jarvis"
    state["time_taken"] = time.time() - start
    return state


def build_jarvis_graph():
    """Build and compile the Jarvis LangGraph."""
    graph = StateGraph(JarvisState)
    
    # Add nodes
    graph.add_node("classify", classify_intent)
    graph.add_node("research", research_node)
    graph.add_node("code", code_node)
    graph.add_node("system", system_node)
    graph.add_node("memory", memory_node)
    graph.add_node("general", general_node)
    
    # Start → classify
    graph.add_edge(START, "classify")
    
    # Classify → route to agent
    graph.add_conditional_edges(
        "classify",
        route_to_agent,
        {
            "research": "research",
            "code": "code",
            "system": "system",
            "memory": "memory",
            "general": "general",
        },
    )
    
    # All agents → END
    graph.add_edge("research", END)
    graph.add_edge("code", END)
    graph.add_edge("system", END)
    graph.add_edge("memory", END)
    graph.add_edge("general", END)
    
    return graph.compile()


# Singleton compiled graph
jarvis = build_jarvis_graph()


async def ask_jarvis(message: str) -> dict:
    """Send a message to Jarvis and get a response."""
    initial_state = JarvisState(
        user_message=message,
        agent_type="",
        messages=[],
        response="",
        agent_name="",
        time_taken=0.0,
    )
    
    result = jarvis.invoke(initial_state)
    
    return {
        "response": result["response"],
        "agent": result["agent_name"],
        "time_taken": round(result["time_taken"], 2),
    }
