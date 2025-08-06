from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Allow frontend connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to specific origin in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store active WebSocket connections
connections = {}

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await websocket.accept()
    
    if session_id not in connections:
        connections[session_id] = set()
    connections[session_id].add(websocket)

    try:
        while True:
            data = await websocket.receive_text()
            for connection in connections[session_id]:
                if connection != websocket:  # Don't send to sender
                    await connection.send_text(data)
    except WebSocketDisconnect:
        connections[session_id].remove(websocket)
        if not connections[session_id]:  # Remove session if empty
            del connections[session_id]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000, log_level="info")
