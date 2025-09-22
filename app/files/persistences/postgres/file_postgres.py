from typing import List, Optional
from app.files.domain.bo.file_bo import FileBO
from app.files.domain.persistences.file_interface import FileInterface
from app.files.models import FileDB

class FilePostgresPersistence(FileInterface):
    async def create_file(self, file: FileBO) -> FileBO:
        file_db = await FileDB.create(
            owner_id=file.owner_id,
            name=file.name,
            description=file.description,
            content=file.content,
            content_type=file.content_type,
        )
        return FileBO(
            id=file_db.id,
            owner_id=file_db.owner_id,
            name=file_db.name,
            description=file_db.description,
            content=file_db.content,
            content_type=file_db.content_type,
        )

    async def get_file(self, file_id: int) -> Optional[FileBO]:
        file_db = await FileDB.get_or_none(id=file_id)
        if not file_db:
            return None
        return FileBO(
            id=file_db.id,
            owner_id=file_db.owner_id,
            name=file_db.name,
            description=file_db.description,
            content=file_db.content,
            content_type=file_db.content_type,
        )

    async def list_files(self, owner_id: int) -> List[FileBO]:
        files_db = await FileDB.filter(owner_id=owner_id).all()
        return [
            FileBO(
                id=f.id,
                owner_id=f.owner_id,
                name=f.name,
                description=f.description,
                content=f.content,
                content_type=f.content_type,
            )
            for f in files_db
        ]

    async def delete_file(self, file_id: int) -> bool:
        deleted = await FileDB.filter(id=file_id).delete()
        return deleted > 0

    async def set_content(self, file_id: int, data: bytes, content_type: Optional[str]) -> bool:
        updated = await FileDB.filter(id=file_id).update(content=data, content_type=content_type)
        return updated > 0
