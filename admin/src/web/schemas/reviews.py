from marshmallow import Schema, fields, validates, ValidationError, validate
from datetime import datetime


class ReviewFilterSchema(Schema):
    """Schema para filtros de búsqueda de reseñas"""

    estado = fields.Str(
        validate=validate.OneOf(["Pendiente", "Aprobada", "Rechazada"]),
        allow_none=True,
        load_default=None,
    )
    site_id = fields.Int(allow_none=True, load_default=None)
    rating_min = fields.Int(
        validate=validate.Range(min=1, max=5), allow_none=True, load_default=None
    )
    rating_max = fields.Int(
        validate=validate.Range(min=1, max=5), allow_none=True, load_default=None
    )
    fecha_desde = fields.Date(allow_none=True, load_default=None)
    fecha_hasta = fields.Date(allow_none=True, load_default=None)
    usuario_email = fields.Str(allow_none=True, load_default=None)

    # Paginación y orden
    page = fields.Int(load_default=1)
    per_page = fields.Int(load_default=25)
    sort_by = fields.Str(
        validate=validate.OneOf(
            ["fecha_asc", "fecha_desc", "rating_asc", "rating_desc"]
        ),
        load_default="fecha_desc",
    )


class ReviewSchema(Schema):
    """Schema para serialización de reseñas"""

    id = fields.Int(dump_only=True)
    site_id = fields.Int(required=True)
    site_name = fields.Method("get_site_name")
    oauth_user_id = fields.Int()
    user_email = fields.Method("get_user_email")
    user_alias = fields.Method("get_user_alias")
    rating = fields.Int(required=True, validate=validate.Range(min=1, max=5))
    comment = fields.Str(required=True)
    estado = fields.Str()
    motivo_rechazo = fields.Str(allow_none=True)
    moderado_por = fields.Int(allow_none=True)
    moderador_email = fields.Method("get_moderador_email")
    fecha_moderacion = fields.DateTime(allow_none=True)
    creado = fields.DateTime(dump_only=True)
    actualizado = fields.DateTime(dump_only=True)

    def get_site_name(self, obj):
        return obj.site.nombre if obj.site else None

    def get_user_email(self, obj):
        if obj.oauth_user:
            return obj.oauth_user.email
        return "Usuario anónimo"

    def get_user_alias(self, obj):
        if obj.oauth_user:
            return obj.oauth_user.name or obj.oauth_user.email
        return "Anónimo"

    def get_moderador_email(self, obj):
        if obj.moderador:
            return obj.moderador.email
        return None


class ReviewModerateSchema(Schema):
    """Schema para aprobar/rechazar reseñas"""

    motivo = fields.Str(validate=validate.Length(max=200))

    @validates("motivo")
    def validate_motivo(self, value, **kwargs):
        if value and len(value.strip()) == 0:
            raise ValidationError("El motivo no puede estar vacío")


class ReviewDetailSchema(Schema):
    """Schema para detalle completo de reseña"""

    id = fields.Int(dump_only=True)
    site_id = fields.Int()
    site_name = fields.Method("get_site_name")
    site_city = fields.Method("get_site_city")
    site_province = fields.Method("get_site_province")
    oauth_user_id = fields.Int()
    user_email = fields.Method("get_user_email")
    user_name = fields.Method("get_user_name")
    user_alias = fields.Method("get_user_alias")
    rating = fields.Int()
    comment = fields.Str()
    estado = fields.Str()
    motivo_rechazo = fields.Str(allow_none=True)
    moderado_por = fields.Int(allow_none=True)
    moderador_email = fields.Method("get_moderador_email")
    moderador_nombre = fields.Method("get_moderador_nombre")
    fecha_moderacion = fields.DateTime(allow_none=True)
    creado = fields.DateTime(dump_only=True)
    actualizado = fields.DateTime(dump_only=True)

    def get_site_name(self, obj):
        return obj.site.nombre if obj.site else None

    def get_site_city(self, obj):
        return obj.site.ciudad if obj.site else None

    def get_site_province(self, obj):
        return obj.site.provincia if obj.site else None

    def get_user_email(self, obj):
        if obj.oauth_user:
            return obj.oauth_user.email
        return "Usuario anónimo"

    def get_user_name(self, obj):
        if obj.oauth_user:
            return obj.oauth_user.name
        return None

    def get_user_alias(self, obj):
        if obj.oauth_user:
            return obj.oauth_user.name or obj.oauth_user.email
        return "Anónimo"

    def get_moderador_email(self, obj):
        if obj.moderador:
            return obj.moderador.email
        return None

    def get_moderador_nombre(self, obj):
        if obj.moderador:
            return f"{obj.moderador.nombre} {obj.moderador.apellido}"
        return None
