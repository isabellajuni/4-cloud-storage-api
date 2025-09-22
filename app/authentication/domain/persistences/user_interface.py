from abc import ABC, abstractmethod
from typing import Optional
from app.authentication.domain.bo.user_bo import UserBO

class UserInterface(ABC):
    @abstractmethod
    async def create_user(self, user: UserBO) -> UserBO:
        pass

    @abstractmethod
    async def get_user_by_email(self, email: str) -> Optional[UserBO]:
        pass

    @abstractmethod
    async def get_user_by_external_id(self, external_id: int) -> Optional[UserBO]:
        pass
