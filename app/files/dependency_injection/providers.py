from app.files.persistences.redis.file_meta_store import FileMetaStore
from app.files.persistences.s3.file_content_store import FileContentStore

def get_meta_store() -> FileMetaStore:
    return FileMetaStore()

def get_content_store() -> FileContentStore:
    return FileContentStore()
