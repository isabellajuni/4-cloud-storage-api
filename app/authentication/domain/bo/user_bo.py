from pydantic import BaseModel
from typing import Optional

class UserBO(BaseModel):
    id: Optional[int] = None
    external_id: int
    email: str
    password_hash: str
    name: Optional[str] = None
