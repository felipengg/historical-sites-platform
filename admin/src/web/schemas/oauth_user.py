from marshmallow_sqlalchemy import SQLAlchemyAutoSchema
from marshmallow import fields
from src.core.models.oauth_user import OAuthUser

class OAuthUserSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = OAuthUser
        load_instance = False
        include_fk = False
        include_relationships = False
        exclude = ("google_id", "updated_at", "content_hash", "creado")  # sensitive / not needed
        ordered = True

    created_at = fields.DateTime(format="%Y-%m-%dT%H:%M:%S")

oauth_user_schema = OAuthUserSchema()