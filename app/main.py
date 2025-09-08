from fastapi import FastAPI
from app.authentication.router import router as auth_router
from app.files.router import router as files_router

app = FastAPI(title="Cloud Storage API", version="1.0.0")

app.include_router(auth_router, prefix="/auth", tags=["authentication"])
app.include_router(files_router, prefix="/files", tags=["files"])

@app.get("/")
def root():
    return {"status": "ok"}
