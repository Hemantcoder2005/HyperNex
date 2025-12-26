from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import os

def create_Chat_router():
    router = APIRouter()
    active_connections = set()
    ws_type_tracker = {}
    SECRET_KEY = os.getenv("AUTH_KEY", "supersecret123")

    @router.websocket("/chat")
    async def chat_websocket(websocket: WebSocket):
        await websocket.accept()
        try:
            data = await websocket.receive_json()
            client_key = data.get("key")
            ws_type = data.get("type", "listener")
            if client_key != SECRET_KEY:
                await websocket.close(code=4001)
                return
            active_connections.add(websocket)
            ws_type_tracker[websocket] = ws_type
            while True:
                msg = await websocket.receive_json()
                if ws_type_tracker[websocket] == "listener":
                    await websocket.send_json({"error": "You are a listener, not allowed to send messages."})
                    continue
                for connection in list(active_connections):
                    try:
                        if ws_type_tracker.get(connection) == "listener":
                            await connection.send_json({"from": "speaker", "message": msg})
                    except Exception:
                        active_connections.discard(connection)
                        ws_type_tracker.pop(connection, None)
        except WebSocketDisconnect:
            active_connections.discard(websocket)
            ws_type_tracker.pop(websocket, None)

    return router
