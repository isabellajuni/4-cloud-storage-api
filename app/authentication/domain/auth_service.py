from passlib.context import CryptContext
from jose import jwt
from os import getenv
from uuid import uuid4
from app.authentication.persistences.redis.session_store import SessionStore

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
JWT_SECRET = getenv("JWT_SECRET", "devsecret")
JWT_ALG = "HS256"

class AuthService:
    def __init__(self, store: SessionStore):
        self.store = store

    def register(self, user_id: str, password: str, name: str | None = None):
        if self.store.user_exists(user_id):
            return None
        password_hash = pwd_ctx.hash(password)
        self.store.set_user(user_id, {"id": user_id, "name": name or ""})
        self.store.set_password(user_id, password_hash)
        return {"id": user_id, "name": name or ""}

    def login(self, user_id: str, password: str):
        user = self.store.get_user(user_id)
        if not user:
            return None
        password_hash = self.store.get_password(user_id)
        if not password_hash or not pwd_ctx.verify(password, password_hash):
            return None
        token_id = str(uuid4())
        token = jwt.encode({"sub": user_id, "jti": token_id}, JWT_SECRET, algorithm=JWT_ALG)
        self.store.new_session(token, user_id)
        return {"token": token}

    def logout(self, token: str):
        self.store.delete_session(token)
        return True

    def introspect(self, token: str):
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
        except Exception:
            return None
        user_id = self.store.get_session(token)
        if not user_id:
            return None
        user = self.store.get_user(user_id)
        return {"user": {"id": user_id, "name": user.get("name", "")}}
