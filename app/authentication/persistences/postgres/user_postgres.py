from typing import Optional
from app.authentication.domain.bo.user_bo import UserBO
from app.authentication.domain.persistences.user_interface import UserInterface
from app.authentication.models import UserDB

class UserPostgresPersistence(UserInterface):
    async def create_user(self, user: UserBO) -> UserBO:
        user_db = await UserDB.create(
            external_id=user.external_id,
            email=user.email,
            password_hash=user.password_hash,
            name=user.name,
        )
        return UserBO(
            id=user_db.id,
            external_id=user_db.external_id,
            email=user_db.email,
            password_hash=user_db.password_hash,
            name=user_db.name,
        )

    async def get_user_by_email(self, email: str) -> Optional[UserBO]:
        user_db = await UserDB.get_or_none(email=email)
        if not user_db:
            return None
        return UserBO(
            id=user_db.id,
            external_id=user_db.external_id,
            email=user_db.email,
            password_hash=user_db.password_hash,
            name=user_db.name,
        )

    async def get_user_by_external_id(self, external_id: int) -> Optional[UserBO]:
        user_db = await UserDB.get_or_none(external_id=external_id)
        if not user_db:
            return None
        return UserBO(
            id=user_db.id,
            external_id=user_db.external_id,
            email=user_db.email,
            password_hash=user_db.password_hash,
            name=user_db.name,
        )
