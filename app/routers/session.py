from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Any, Dict
from app.core.session_store import store

router = APIRouter(prefix="/session", tags=["session"])

class StateUpdate(BaseModel):
    updates: Dict[str, Any]

@router.post("/create")
async def create_session():
    session_id = await store.create_session()
    return {"session_id": session_id}

@router.get("/{session_id}/state")
async def get_state(session_id: str):
    if not await store.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    return await store.get_state(session_id)

@router.patch("/{session_id}/state")
async def update_state(session_id: str, body: StateUpdate):
    if not await store.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    await store.update_state(session_id, body.updates)
    return {"ok": True, "state": await store.get_state(session_id)}

@router.delete("/{session_id}")
def delete_session(session_id: str):
    store.delete_session(session_id)
    return {"ok": True}
