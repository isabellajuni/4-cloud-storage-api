from abc import ABC, abstractmethod
from typing import List, Optional
from app.files.domain.bo.file_bo import FileBO

class FileInterface(ABC):
    @abstractmethod
    async def create_file(self, file: FileBO) -> FileBO:
        pass

    @abstractmethod
    async def get_file(self, file_id: int) -> Optional[FileBO]:
        pass

    @abstractmethod
    async def list_files(self, owner_id: int) -> List[FileBO]:
        pass

    @abstractmethod
    async def delete_file(self, file_id: int) -> bool:
        pass

    @abstractmethod
    async def set_content(self, file_id: int, data: bytes, content_type: str | None) -> bool:
        pass
