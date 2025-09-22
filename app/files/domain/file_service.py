from typing import Optional, List
from app.files.persistences.redis.file_meta_store import FileMetaStore
from app.files.persistences.s3.file_content_store import FileContentStore
from pypdf import PdfReader, PdfWriter
import io

class FileService:
    def __init__(self, meta: FileMetaStore, content: FileContentStore):
        self.meta = meta
        self.content = content

    def create_metadata(self, owner: str, name: str, description: Optional[str]) -> dict:
        return self.meta.create(owner, name, description)

    def upload_content(self, file_id: str, data: bytes, content_type: Optional[str]) -> bool:
        meta = self.meta.get(file_id)
        if not meta:
            return False
        self.content.put(file_id, data, content_type)
        self.meta.update_content_info(file_id, content_type or "", len(data))
        return True

    def get_info(self, file_id: str, with_url: bool = True) -> dict | None:
        meta = self.meta.get(file_id)
        if not meta:
            return None
        out = dict(meta)
        if with_url and int(meta.get("size", "0")) > 0:
            out["presigned_url"] = self.content.presigned_url(file_id)
        return out

    def delete(self, file_id: str) -> bool:
        meta = self.meta.get(file_id)
        if not meta:
            return False
        if int(meta.get("size", "0")) > 0:
            self.content.delete(file_id)
        return self.meta.delete(file_id)

    def list_user_files(self, owner: str) -> list[dict]:
        return self.meta.list_by_owner(owner)

    def merge_pdfs(self, owner: str, file_ids: List[str]) -> dict | None:
        writer = PdfWriter()
        for fid in file_ids:
            meta = self.meta.get(fid)
            if not meta or meta.get("owner") != owner:
                return None
            if not meta.get("content_type", "").endswith("pdf"):
                return None
            data = self.content.get_bytes(fid)
            reader = PdfReader(io.BytesIO(data))
            for page in reader.pages:
                writer.add_page(page)
        buf = io.BytesIO()
        writer.write(buf)
        buf.seek(0)
        merged = self.meta.create(owner, "merged.pdf", "merged")
        self.content.put(merged["id"], buf.getvalue(), "application/pdf")
        self.meta.update_content_info(merged["id"], "application/pdf", len(buf.getvalue()))
        return merged
