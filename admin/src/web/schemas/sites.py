from marshmallow import EXCLUDE, fields, post_load, pre_load
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema
from src.core.models.SitioHistorico import HistoricSite
from src.core.models.Tag import Tag
from src.core.models.SiteReview import SiteReview
from src.core.models.ImagenesSitioHistorico import ImagenesSitioHistorico

from werkzeug.datastructures import ImmutableMultiDict

from src.web.utils.minio_urls import get_presigned_url


class HistoricSiteSchema(SQLAlchemyAutoSchema):
    ## Mapear a nombres requeridos por la consigna
    name = fields.Str(attribute="nombre")
    description = fields.Str(attribute="descripcion_completa")
    short_description = fields.Str(attribute="descripcion_breve")
    city = fields.Str(attribute="ciudad")
    province = fields.Str(attribute="provincia")
    country = fields.Str(attribute="pais")
    category = fields.Str(attribute="categoria")
    lat = fields.Float(attribute="latitud")
    long = fields.Float(attribute="longitud")
    

    state_of_conservation = fields.Str(attribute="estado_conservacion")
    inauguration_year = fields.Int(attribute="anio_inauguracion")

    inserted_at = fields.DateTime(attribute="creado", dump_only=True)
    updated_at = fields.DateTime(attribute="actualizado", dump_only=True)

    tags = fields.Method("get_tags")
    imagen = fields.Method("get_image_url")
    gallery = fields.Method("get_gallery_url")
    rating = fields.Method("get_rating")

    def get_rating(self, obj):
        if obj:
            return obj.get_puntuacion_media(obj.id)
        return None

    def get_image_url(self, obj):
        if obj.imagen:
            return get_presigned_url(obj.imagen)
        return None

    def get_gallery_url(self, obj):
        gallery = ImagenesSitioHistorico.get_by_site_id(sitio_id=obj.id)
        if gallery and len(gallery) > 0:
            return [get_presigned_url(img.image_path) for img in gallery]
        return None

    def get_tags(self, obj):
        if obj.etiquetas:
            return [tag.nombre for tag in obj.etiquetas]
        return []

    class Meta:
        model = HistoricSite
        load_instance = False
        include_fk = True
        exclude = (
            "content_hash",
            "creado",
            "actualizado",
            "deleted",
            "nombre",
            "descripcion_breve",
            "descripcion_completa",
            "ciudad",
            "provincia",
            "categoria",
            "latitud",
            "pais",
            "longitud",
            "location",
            "estado_conservacion",
            "anio_inauguracion",
            "visible",
        )


class HistoricSiteFormSchema(SQLAlchemyAutoSchema):
    user_id = fields.Int()

    name = fields.Str(required=True)
    description = fields.Str(required=True)
    short_description = fields.Str(required=True)

    city = fields.Str(required=True)
    province = fields.Str(required=True)
    country = fields.Str(required=True)
    category = fields.Str(required=True)

    tags = fields.Str()

    lat = fields.Float(required=True)
    long = fields.Float(required=True)

    state_of_conservation = fields.Str(required=True)
    inauguration_year = fields.Int()
    tags = fields.Str()

    image = fields.Str()

    @post_load
    def transform_args(self, data, **kwargs):

        field_mapping = {
            "name": "nombre",
            "description": "descripcion_completa",
            "short_description": "descripcion_breve",
            "city": "ciudad",
            "province": "provincia",
            "country": "pais",
            "category": "categoria",
            "lat": "latitud",
            "long": "longitud",
            "state_of_conservation": "estado_conservacion",
            "inauguration_year": "anio_inauguracion",
            "image": "imagen",
        }
        transformed = []
        for key, value in data.items():
            if key == "tags" and value:
                tag_names = [tag.strip() for tag in value.split(",")]
                tag_ids = Tag.map_to_id(tag_names)
                tags = Tag.map_id(ids=tag_ids)
                transformed.append(("etiquetas", tags))

            elif key in field_mapping:
                transformed.append((field_mapping[key], value))
            else:
                transformed.append((key, value))
        return ImmutableMultiDict(transformed)


class SiteFilterSchema(SQLAlchemyAutoSchema):
    text = fields.Str()
    city = fields.Str()
    province = fields.Str()
    visible = fields.Bool()
    name = fields.Str()
    description = fields.Str()

    tags = fields.Str()

    lat = fields.Float()
    long = fields.Float()
    radius = fields.Float()

    # Campos de paginación y ordenamiento (se ignoran en el transform, agrego campos adicionales que tal vez rompan la consulta)
    page = fields.Int(load_only=False, dump_only=False)
    per_page = fields.Int(load_only=False, dump_only=False)
    order_by = fields.Str(load_only=False, dump_only=False)
    order = fields.Str(load_only=False, dump_only=False)
    ordenar_por = fields.Str(load_only=False, dump_only=False)
    
    class Meta:
        unknown = EXCLUDE
        
    @pre_load
    def log_unknown_fields(self, data, **kwargs):
        valid_fields = set(self.fields.keys())
        incoming_fields = set(data.keys())
        unknown = incoming_fields - valid_fields

        if unknown:
            print("Unknown fields excluded by schema:", unknown)

        return data

    @post_load
    def transform_filters(self, data, **kwargs):
        # Excluir campos de paginación del resultado transformado
        pagination_fields = {"page", "per_page", "order_by", "order", "ordenar_por"}

        field_mapping = {
            "text": "texto",
            "city": "ciudad",
            "description": "descripcion_completa",
            "province": "provincia",
            "name": "nombre",
            "visible": "visible",
            "tags": "etiquetas"
        }

        transformed = []
        for key, value in data.items():
            # Ignorar campos de paginación
            if key in pagination_fields:
                continue
                
            if key == 'tags':
                if value is None:
                    continue

                value = value.strip()

                # si viene vacío NO hacemos nada
                if value == "":
                    continue

                # obtener slugs reales
                tag_names = [t.strip() for t in value.split(",") if t.strip() != ""]
                if not tag_names:
                    continue

                tag_ids = Tag.map_to_id(tag_names)
                for tag_id in tag_ids:
                    transformed.append(('etiquetas', int(tag_id)))
                continue

            elif key in field_mapping:
                transformed.append((field_mapping[key], value))
            else:
                transformed.append((key, value))
        return ImmutableMultiDict(transformed)


class SiteReviewSchema(SQLAlchemyAutoSchema):
    inserted_at = fields.DateTime(attribute="creado", dump_only=True)
    updated_at = fields.DateTime(attribute="actualizado", dump_only=True)
    user_email = fields.Method("get_user_email")
    user_alias = fields.Method("get_user_alias")

    def get_user_email(self, obj):
        """Obtiene el email del usuario que creó la reseña"""
        try:
            return obj.oauth_user.email
        except AttributeError:
            return "Usuario anónimo"

    def get_user_alias(self, obj):
        """Obtiene el alias del usuario que creó la reseña"""
        if obj.oauth_user:
            return obj.oauth_user.name or obj.oauth_user.email
        return "Anónimo"

    class Meta:
        model = SiteReview
        load_instance = False
        include_fk = True
        exclude = ("content_hash", "creado", "actualizado")


site_schema = HistoricSiteSchema()
sites_schema = HistoricSiteSchema(many=True)
site_filter_schema = SiteFilterSchema()
site_form_schema = HistoricSiteFormSchema()
review_schema = SiteReviewSchema()
reviews_schema = SiteReviewSchema(many=True)
