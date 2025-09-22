from pydantic import BaseModel
from typing import Optional

class FileBO(BaseModel):
    id: Optional[int] = None
    owner_id: int
    name: str
    description: Optional[str] = None
    content: Optional[bytes] = None
    content_type: Optional[str] = None
