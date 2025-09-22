from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, EmailStr
from app.authentication.dependency_injection.session_provider import get_session_store
from app.authentication.domain.auth_service import AuthService, SessionStore

router = APIRouter(prefix="/auth", tags=["authentication"])

class RegisterIn(BaseModel):
    user_id: EmailStr | str
    password: str
    name: str | None = None

class LoginIn(BaseModel):
    user_id: EmailStr | str
    password: str

def get_auth_service(store: SessionStore = Depends(get_session_store)) -> AuthService:
    return AuthService(store)

@router.post("/register")
def register(payload: RegisterIn, svc: AuthService = Depends(get_auth_service)):
    created = svc.register(str(payload.user_id), payload.password, payload.name)
    if not created:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")
    return {"id": created["id"], "name": created["name"]}

@router.post("/login")
def login(payload: LoginIn, svc: AuthService = Depends(get_auth_service)):
    out = svc.login(str(payload.user_id), payload.password)
    if not out:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    return {"token": out["token"]}

@router.post("/logout")
def logout(Auth: str = Header(..., convert_underscores=False), svc: AuthService = Depends(get_auth_service)):
    svc.logout(Auth)
    return {"ok": True}

@router.get("/introspect")
def introspect(Auth: str = Header(..., convert_underscores=False), svc: AuthService = Depends(get_auth_service)):
    data = svc.introspect(Auth)
    if not data:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return data
