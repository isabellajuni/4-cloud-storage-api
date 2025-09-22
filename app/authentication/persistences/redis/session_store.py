from app.clients.redis_client import redis_client
from datetime import timedelta
import json

class SessionStore:
    def __init__(self, ttl_seconds: int = 3600):
        self.ttl = ttl_seconds

    def set_user(self, user_id: str, user_data: dict):
        redis_client.hset(f"user:{user_id}", mapping=user_data)

    def get_user(self, user_id: str) -> dict | None:
        data = redis_client.hgetall(f"user:{user_id}")
        return data or None

    def user_exists(self, user_id: str) -> bool:
        return redis_client.exists(f"user:{user_id}") == 1

    def set_password(self, user_id: str, password_hash: str):
        redis_client.hset(f"user:{user_id}", mapping={"password_hash": password_hash})

    def get_password(self, user_id: str) -> str | None:
        return redis_client.hget(f"user:{user_id}", "password_hash")

    def new_session(self, token: str, user_id: str):
        redis_client.setex(f"session:{token}", self.ttl, user_id)

    def get_session(self, token: str) -> str | None:
        return redis_client.get(f"session:{token}")

    def delete_session(self, token: str):
        redis_client.delete(f"session:{token}")
