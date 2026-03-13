from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.ws_manager import manager
from app.core.session_store import store

router = APIRouter(tags=["websocket"])

@router.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    if not await store.session_exists(session_id):
        await websocket.close(code=4004)
        return

    await manager.connect(session_id, websocket)

    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "state_update":
                await store.update_state(session_id, data.get("updates", {}))
    except WebSocketDisconnect:
        manager.disconnect(session_id)
