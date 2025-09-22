from fastapi import FastAPI
from tortoise.contrib.fastapi import register_tortoise
from app.authentication.api.router import router as auth_router
from app.files.api.router import router as files_router
from app.config import DATABASE_URL, MODELS

app = FastAPI(title="Cloud Activity 3 API", version="1.0.0")

app.include_router(auth_router, prefix="/auth", tags=["authentication"])
app.include_router(files_router, prefix="/files", tags=["files"])

register_tortoise(
    app,
    db_url=DATABASE_URL,
    modules={"models": MODELS},
    generate_schemas=False,
    add_exception_handlers=True,
)

@app.get("/")
async def root():
    return {"status": "ok"}

@app.get("/healthcheck")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
