from tortoise import fields
from tortoise.models import Model
from app.authentication.models import UserDB

class FileDB(Model):
    id = fields.IntField(pk=True)
    owner = fields.ForeignKeyField("models.UserDB", related_name="files")
    name = fields.CharField(max_length=255)
    description = fields.TextField(null=True)
    content = fields.BinaryField(null=True)
    content_type = fields.CharField(max_length=100, null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "files"
