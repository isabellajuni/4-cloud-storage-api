from app.clients.redis_client import redis_client
from time import time
import json
from typing import Optional

class FileMetaStore:
    def create(self, owner: str, name: str, description: Optional[str]) -> dict:
        file_id = str(int(time() * 1000))
        key = f"file:{file_id}"
        data = {
            "id": file_id,
            "owner": owner,
            "name": name,
            "description": description or "",
            "content_type": "",
            "size": "0",
            "created_at": str(int(time()))
        }
        redis_client.hset(key, mapping=data)
        redis_client.sadd(f"user_files:{owner}", file_id)
        return data

    def update_content_info(self, file_id: str, content_type: str, size: int):
        key = f"file:{file_id}"
        if not redis_client.exists(key):
            return False
        redis_client.hset(key, mapping={"content_type": content_type or "", "size": str(size)})
        return True

    def get(self, file_id: str) -> dict | None:
        key = f"file:{file_id}"
        data = redis_client.hgetall(key)
        return data or None

    def delete(self, file_id: str):
        meta = self.get(file_id)
        if not meta:
            return False
        redis_client.srem(f"user_files:{meta['owner']}", file_id)
        redis_client.delete(f"file:{file_id}")
        return True

    def list_by_owner(self, owner: str) -> list[dict]:
        ids = redis_client.smembers(f"user_files:{owner}") or []
        out = []
        for fid in ids:
            m = self.get(fid)
            if m:
                out.append(m)
        return out
