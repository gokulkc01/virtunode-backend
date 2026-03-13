import redis.asyncio as aioredis
import json
import uuid

# Connect to Redis
redis = aioredis.from_url("redis://localhost:6379", decode_responses=True)

SESSION_TTL = 3600  # sessions expire after 1 hour

class SessionStore:
    async def create_session(self) -> str:
        session_id = str(uuid.uuid4())[:8]
        default_state = {
            "temperature": 25.0,
            "humidity": 60.0,
            "moisture": 50.0,
            "relay": False
        }
        await redis.setex(
            f"session:{session_id}",
            SESSION_TTL,
            json.dumps(default_state)
        )
        return session_id

    async def get_state(self, session_id: str) -> dict:
        data = await redis.get(f"session:{session_id}")
        if not data:
            return {}
        return json.loads(data)

    async def update_state(self, session_id: str, updates: dict):
        data = await redis.get(f"session:{session_id}")
        if not data:
            return
        state = json.loads(data)
        state.update(updates)
        await redis.setex(
            f"session:{session_id}",
            SESSION_TTL,
            json.dumps(state)
        )

    async def delete_session(self, session_id: str):
        await redis.delete(f"session:{session_id}")

    async def session_exists(self, session_id: str) -> bool:
        return await redis.exists(f"session:{session_id}") > 0

store = SessionStore()
