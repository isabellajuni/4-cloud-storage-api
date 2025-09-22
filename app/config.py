from os import getenv

DATABASE_URL = getenv("DB_URL", "postgres://cloud:cloud@localhost:5432/cloud")
MODELS = ["app.authentication.models", "app.files.models", "aerich.models"]

REDIS_HOST = getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(getenv("REDIS_PORT", 6379))

MINIO_ENDPOINT = getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = getenv("MINIO_ACCESS_KEY", "minioadmin")
MINIO_SECRET_KEY = getenv("MINIO_SECRET_KEY", "minioadmin")
MINIO_BUCKET = getenv("MINIO_BUCKET", "mybucket")
