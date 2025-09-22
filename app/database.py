from app.config import DATABASE_URL, MODELS

TORTOISE_ORM = {
    "connections": {"default": DATABASE_URL},
    "apps": {
        "models": {
            "models": MODELS,
            "default_connection": "default",
        }
    },
}
