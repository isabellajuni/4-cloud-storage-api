from app.clients.minio_client import minio_client
from app.config import MINIO_BUCKET
import io
from datetime import timedelta

class FileContentStore:
    def put(self, file_id: str, content: bytes, content_type: str | None):
        minio_client.put_object(MINIO_BUCKET, file_id, io.BytesIO(content), length=len(content), content_type=content_type or "application/octet-stream")

    def get_bytes(self, file_id: str) -> bytes:
        obj = minio_client.get_object(MINIO_BUCKET, file_id)
        data = obj.read()
        obj.close()
        obj.release_conn()
        return data

    def delete(self, file_id: str):
        minio_client.remove_object(MINIO_BUCKET, file_id)

    def presigned_url(self, file_id: str, minutes: int = 10) -> str:
        return minio_client.presigned_get_object(MINIO_BUCKET, file_id, expires=timedelta(minutes=minutes))
