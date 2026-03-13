from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from app.core.executor import execute_script
from app.core.session_store import store

router = APIRouter(prefix="/execute", tags=["execute"])

class ExecuteRequest(BaseModel):
    session_id: str
    script: str

@router.post("/")
async def execute(req: ExecuteRequest, background_tasks: BackgroundTasks):
    if not await store.session_exists(req.session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    if not req.script.strip():
        raise HTTPException(status_code=400, detail="Script cannot be empty")

    background_tasks.add_task(execute_script, req.session_id, req.script)
    return {"ok": True, "session_id": req.session_id}
