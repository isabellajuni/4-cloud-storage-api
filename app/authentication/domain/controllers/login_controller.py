from app.authentication.domain.persistences.user_interface import UserInterface
from passlib.hash import bcrypt
from jose import jwt
import os

SECRET_KEY = os.getenv("SECRET_KEY", "secret")
ALGORITHM = "HS256"

class LoginController:
    def __init__(self, user_persistence: UserInterface):
        self.user_persistence = user_persistence

    async def __call__(self, email: str, password: str) -> str | None:
        user = await self.user_persistence.get_user_by_email(email)
        if not user or not bcrypt.verify(password, user.password_hash):
            return None
        token = jwt.encode({"sub": str(user.external_id)}, SECRET_KEY, algorithm=ALGORITHM)
        return token
