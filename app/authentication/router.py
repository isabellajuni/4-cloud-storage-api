from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext
import uuid

router = APIRouter(tags=["authentication"])


pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
users_by_email: dict[str, dict] = {}
users_by_id: dict[int, dict] = {}
_user_id_seq = 1
sessions: dict[str, int] = {}

class RegisterIn(BaseModel):
    email: EmailStr
    password: str

class RegisterOut(BaseModel):
    user_id: int

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class LoginOut(BaseModel):
    token: str

class IntrospectOut(BaseModel):
    user_id: int
    email: EmailStr
    active: bool

@router.post("/register", response_model=RegisterOut, status_code=201)
def register(body: RegisterIn):
    global _user_id_seq
    email = body.email.lower()
    if email in users_by_email:
        raise HTTPException(status_code=409, detail="User already exists")
    user_id = _user_id_seq
    _user_id_seq += 1
    users_by_email[email] = {
        "user_id": user_id,
        "email": email,
        "password_hash": pwd_ctx.hash(body.password),
    }
    users_by_id[user_id] = users_by_email[email]
    return {"user_id": user_id}

@router.post("/login", response_model=LoginOut)
def login(body: LoginIn):
    email = body.email.lower()
    u = users_by_email.get(email)
    if not u or not pwd_ctx.verify(body.password, u["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = uuid.uuid4().hex
    sessions[token] = u["user_id"]
    return {"token": token}

@router.post("/logout")
def logout(Auth: str = Header(..., description="Session token")):
    if Auth not in sessions:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    sessions.pop(Auth, None)
    return {"status": "logged out"}

@router.get("/introspect", response_model=IntrospectOut)
def introspect(Auth: str = Header(..., description="Session token")):
    uid = sessions.get(Auth)
    if not uid:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    u = users_by_id[uid]
    return {"user_id": uid, "email": u["email"], "active": True}
