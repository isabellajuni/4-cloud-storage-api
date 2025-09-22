from fastapi import APIRouter, Depends, Header, HTTPException, status, UploadFile, File
from pydantic import BaseModel
from typing import Optional, List
from app.authentication.dependency_injection.current_user import get_current_user_id
from app.files.dependency_injection.providers import get_meta_store, get_content_store
from app.files.domain.file_service import FileService
from app.files.persistences.redis.file_meta_store import FileMetaStore
from app.files.persistences.s3.file_content_store import FileContentStore

router = APIRouter(prefix="/files", tags=["files"])

class CreateFileIn(BaseModel):
    name: str
    description: Optional[str] = None

class MergeIn(BaseModel):
    ids: List[str]

def get_service(meta: FileMetaStore = Depends(get_meta_store), content: FileContentStore = Depends(get_content_store)) -> FileService:
    return FileService(meta, content)

@router.get("")
def list_files(user_id: str = Depends(get_current_user_id), svc: FileService = Depends(get_service)):
    return {"files": svc.list_user_files(user_id)}

@router.post("")
def create_file(payload: CreateFileIn, user_id: str = Depends(get_current_user_id), svc: FileService = Depends(get_service)):
    meta = svc.create_metadata(user_id, payload.name, payload.description)
    return {"id": meta["id"]}

@router.get("/{file_id}")
def get_file(file_id: str, user_id: str = Depends(get_current_user_id), svc: FileService = Depends(get_service)):
    meta = svc.get_info(file_id, with_url=True)
    if not meta or meta.get("owner") != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return meta

@router.delete("/{file_id}")
def delete_file(file_id: str, user_id: str = Depends(get_current_user_id), svc: FileService = Depends(get_service)):
    meta = svc.get_info(file_id, with_url=False)
    if not meta or meta.get("owner") != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    ok = svc.delete(file_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return {"deleted": file_id}

@router.post("/{file_id}")
async def upload_content(file_id: str, file: UploadFile = File(...), user_id: str = Depends(get_current_user_id), svc: FileService = Depends(get_service)):
    meta = svc.get_info(file_id, with_url=False)
    if not meta or meta.get("owner") != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    data = await file.read()
    ok = svc.upload_content(file_id, data, file.content_type or "application/octet-stream")
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    return {"id": file_id, "size": len(data)}

@router.post("/merge")
def merge_pdfs(payload: MergeIn, user_id: str = Depends(get_current_user_id), svc: FileService = Depends(get_service)):
    merged = svc.merge_pdfs(user_id, payload.ids)
    if not merged:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid files")
    return {"id": merged["id"]}
