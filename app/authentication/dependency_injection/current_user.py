from fastapi import Header, HTTPException, status, Depends
from app.authentication.dependency_injection.session_provider import get_session_store
from app.authentication.domain.auth_service import AuthService, SessionStore

def get_auth_service(store: SessionStore = Depends(get_session_store)) -> AuthService:
    return AuthService(store)

def get_current_user_id(Auth: str = Header(..., convert_underscores=False), svc: AuthService = Depends(get_auth_service)) -> str:
    data = svc.introspect(Auth)
    if not data:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return data["user"]["id"]
