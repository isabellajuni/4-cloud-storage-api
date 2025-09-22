from app.authentication.persistences.redis.session_store import SessionStore

def get_session_store() -> SessionStore:
    return SessionStore(ttl_seconds=3600)
