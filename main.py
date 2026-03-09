"""
Jarvis — Personal AI Assistant
FastAPI server with WebSocket chat and static file serving.
"""

import asyncio
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn

# Try to set up observability (non-critical)
from observability.tracer import setup_phoenix
setup_phoenix()

from agents.orchestrator import ask_jarvis

app = FastAPI(title="Jarvis AI Assistant")

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def root():
    """Serve the main UI."""
    return FileResponse("static/index.html")


@app.websocket("/ws/chat")
async def chat_websocket(websocket: WebSocket):
    """WebSocket endpoint for real-time chat."""
    await websocket.accept()
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message = json.loads(data)
            user_text = message.get("text", "").strip()
            
            if not user_text:
                continue
            
            # Send "thinking" status
            await websocket.send_text(json.dumps({
                "type": "status",
                "agent": "Jarvis",
                "status": "thinking",
            }))
            
            # Run Jarvis in a thread to not block the event loop
            result = await asyncio.to_thread(ask_jarvis_sync, user_text)
            
            # Send the response
            await websocket.send_text(json.dumps({
                "type": "response",
                "text": result["response"],
                "agent": result["agent"],
                "time_taken": result["time_taken"],
            }))
    
    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_text(json.dumps({
                "type": "error",
                "text": f"Something went wrong: {str(e)}",
            }))
        except:
            pass


def ask_jarvis_sync(message: str) -> dict:
    """Synchronous wrapper for ask_jarvis."""
    import asyncio
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(ask_jarvis(message))
    finally:
        loop.close()


if __name__ == "__main__":
    print("\nJarvis is starting up...")
    print("  UI:      http://localhost:8000")
    print("  Phoenix: http://localhost:6006")
    print("  Make sure Ollama is running: ollama serve\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)
