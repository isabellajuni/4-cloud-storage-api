from fastapi import APIRouter, HTTPException, Header, UploadFile, File
from pydantic import BaseModel
from typing import Optional, List
from PyPDF2 import PdfReader, PdfWriter
import io, base64

from app.authentication.router import sessions, users_by_id

router = APIRouter()

files_db: dict[int, dict] = {}
_file_id_seq = 1

class FileCreateIn(BaseModel):
    name: str
    description: Optional[str] = None
    content_type: Optional[str] = None

class FileInfoOut(BaseModel):
    id: int
    owner_id: int
    name: str
    description: Optional[str] = None
    content_type: Optional[str] = None
    has_content: bool

class FileDetailOut(FileInfoOut):
    content_base64: Optional[str] = None

class MergeIn(BaseModel):
    left_id: int
    right_id: int

def get_current_user_id(token: str) -> int:
    uid = sessions.get(token)
    if not uid:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return uid

def require_owner(fid: int, uid: int) -> dict:
    f = files_db.get(fid)
    if not f:
        raise HTTPException(status_code=404, detail="File not found")
    if f["owner_id"] != uid:
        raise HTTPException(status_code=403, detail="Forbidden")
    return f

@router.get("", response_model=List[FileInfoOut])
def list_files(Auth: str = Header(...)):
    uid = get_current_user_id(Auth)
    out = []
    for f in files_db.values():
        if f["owner_id"] == uid:
            out.append({
                "id": f["id"],
                "owner_id": f["owner_id"],
                "name": f["name"],
                "description": f.get("description"),
                "content_type": f.get("content_type"),
                "has_content": f.get("content") is not None
            })
    return out

@router.post("", response_model=FileInfoOut, status_code=201)
def create_file(meta: FileCreateIn, Auth: str = Header(...)):
    global _file_id_seq
    uid = get_current_user_id(Auth)
    fid = _file_id_seq
    _file_id_seq += 1
    rec = {
        "id": fid,
        "owner_id": uid,
        "name": meta.name,
        "description": meta.description,
        "content_type": meta.content_type,
        "content": None,
    }
    files_db[fid] = rec
    return {
        "id": fid,
        "owner_id": uid,
        "name": rec["name"],
        "description": rec.get("description"),
        "content_type": rec.get("content_type"),
        "has_content": False
    }

@router.get("/{id}", response_model=FileDetailOut)
def get_file(id: int, Auth: str = Header(...)):
    uid = get_current_user_id(Auth)
    f = require_owner(id, uid)
    content_b64 = base64.b64encode(f["content"]).decode("ascii") if f.get("content") else None
    return {
        "id": f["id"],
        "owner_id": f["owner_id"],
        "name": f["name"],
        "description": f.get("description"),
        "content_type": f.get("content_type"),
        "has_content": f.get("content") is not None,
        "content_base64": content_b64
    }

@router.post("/{id}")
async def upload_content(id: int, Auth: str = Header(...), file: UploadFile = File(...)):
    uid = get_current_user_id(Auth)
    f = require_owner(id, uid)
    data = await file.read()
    f["content"] = data
    f["content_type"] = file.content_type or f.get("content_type")
    return {"status": "content uploaded"}

@router.delete("/{id}")
def delete_file(id: int, Auth: str = Header(...)):
    uid = get_current_user_id(Auth)
    require_owner(id, uid)
    files_db.pop(id, None)
    return {"status": "deleted"}

@router.post("/merge")
def merge_pdfs(body: MergeIn, Auth: str = Header(...)):
    uid = get_current_user_id(Auth)
    left = require_owner(body.left_id, uid)
    right = require_owner(body.right_id, uid)
    if not left.get("content") or not right.get("content"):
        raise HTTPException(status_code=400, detail="Both files must have content")
    try:
        reader_left = PdfReader(io.BytesIO(left["content"]))
        reader_right = PdfReader(io.BytesIO(right["content"]))
    except Exception:
        raise HTTPException(status_code=400, detail="Both files must be valid PDFs")
    writer = PdfWriter()
    for p in reader_left.pages:
        writer.add_page(p)
    for p in reader_right.pages:
        writer.add_page(p)
    buf = io.BytesIO()
    writer.write(buf)
    buf.seek(0)
    merged_bytes = buf.read()
    global _file_id_seq
    fid = _file_id_seq
    _file_id_seq += 1
    files_db[fid] = {
        "id": fid,
        "owner_id": uid,
        "name": f"merge_{left['id']}_{right['id']}.pdf",
        "description": "Merged PDF",
        "content_type": "application/pdf",
        "content": merged_bytes,
    }
    return {"id": fid}
