from app.authentication.domain.bo.user_bo import UserBO
from app.authentication.domain.persistences.user_interface import UserInterface
from passlib.hash import bcrypt
import random

class RegisterController:
    def __init__(self, user_persistence: UserInterface):
        self.user_persistence = user_persistence

    async def __call__(self, email: str, password: str, name: str | None = None) -> UserBO:
        password_hash = bcrypt.hash(password)
        external_id = random.randint(1000, 9999)
        user = UserBO(
            external_id=external_id,
            email=email,
            password_hash=password_hash,
            name=name,
        )
        return await self.user_persistence.create_user(user)

