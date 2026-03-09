"""Arize Phoenix observability — traces all LangChain/LangGraph calls locally."""

import os


def setup_phoenix():
    """Initialize Phoenix tracing. Dashboard available at http://localhost:6006."""
    try:
        import phoenix as px
        from openinference.instrumentation.langchain import LangChainInstrumentor
        
        # Launch Phoenix in the background
        px.launch_app()
        
        # Auto-instrument all LangChain calls
        LangChainInstrumentor().instrument()
        
        print("Phoenix observability started at http://localhost:6006")
        return True
    except Exception as e:
        print(f"Phoenix setup failed (non-critical): {e}")
        print("   Jarvis will work fine without observability.")
        return False
