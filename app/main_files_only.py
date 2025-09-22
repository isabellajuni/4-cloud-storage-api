from fastapi import FastAPI
from app.files.api.router import router as files_router
from app.authentication.api.router import router as auth_router

app = FastAPI()
app.include_router(auth_router)
app.include_router(files_router)
