from typing import List, Optional
from app.files.domain.bo.file_bo import FileBO
from app.files.domain.persistences.file_interface import FileInterface

class FileController:
    def __init__(self, file_persistence: FileInterface):
        self.file_persistence = file_persistence

    async def create_file(self, owner_id: int, name: str, description: str | None = None) -> FileBO:
        file = FileBO(owner_id=owner_id, name=name, description=description)
        return await self.file_persistence.create_file(file)

    async def get_file(self, file_id: int) -> Optional[FileBO]:
        return await self.file_persistence.get_file(file_id)

    async def list_files(self, owner_id: int) -> List[FileBO]:
        return await self.file_persistence.list_files(owner_id)

    async def delete_file(self, file_id: int) -> bool:
        return await self.file_persistence.delete_file(file_id)

