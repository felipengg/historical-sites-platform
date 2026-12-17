from marshmallow_sqlalchemy import SQLAlchemyAutoSchema
from src.core.models.Tag import Tag


class TagSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Tag
        load_instance = False
        include_fk = True
        exclude = ("content_hash", "creado", "actualizado", "created_at")


tag_schema = TagSchema()
tags_schema = TagSchema(many=True)
