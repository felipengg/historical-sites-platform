from sqlalchemy import or_
from src.core.db import db
from src.core.models.Base import BaseModel
from src.core.models.Tag import site_tags
from src.core.models.Tag import Tag
from geoalchemy2.types import Geometry
from geoalchemy2.shape import to_shape
from geoalchemy2.functions import ST_DWithin, ST_SetSRID, ST_MakePoint
from geoalchemy2 import elements as geoelements, Geography


class HistoricSite(BaseModel):
    """
    Modelo que representa un sitio histórico, incluyendo su ubicación, estado de conservación,
    visibilidad, etiquetas asociadas y soporte de historial de cambios.
    """

    __tablename__ = "historic_sites"
    # Valores para calcular unicidad
    __content_hash_attrs__ = ["nombre", "ciudad", "provincia"]

    nombre = db.Column(db.String(150), nullable=False, index=True)
    descripcion_breve = db.Column(db.String(300), nullable=False)
    descripcion_completa = db.Column(db.Text, nullable=False)
    ciudad = db.Column(db.String(100), nullable=False, index=True)
    provincia = db.Column(db.String(100), nullable=False, index=True)
    categoria = db.Column(db.String(100), nullable=False, index=True)
    latitud = db.Column(db.Float, nullable=False)
    longitud = db.Column(db.Float, nullable=False)

    ## Default para testear en Postman sin tener que pasar el dato
    location = db.Column(
        Geometry(geometry_type="POINT", srid=4326),
        nullable=False,
        default=ST_MakePoint(0, 0),
    )

    estado_conservacion = db.Column(
        db.Enum("Bueno", "Regular", "Malo", name="estado_conservacion"),
        nullable=False,
        index=True,
    )
    anio_inauguracion = db.Column(db.Integer, nullable=True, index=True)
    visible = db.Column(db.Boolean, default=False, index=True)

    imagen = db.Column(db.String(255), nullable=True)  # ruta en MinIO

    pais = db.Column(db.String(100), nullable=False, index=True, default="AR")

    ## Temporal hasta integrar el login, se usa para hardcodear ejemplos
    user_id = 1

    # borrado lógico para que solo Admin pueda “eliminar”
    deleted = db.Column(db.Boolean, default=False, index=True)

    # M:N con etiquetas
    etiquetas = db.relationship("Tag", secondary=site_tags, back_populates="sitios")

    # Conteo de visitas
    visits = db.Column(db.Integer, default=0)

    @classmethod
    def crear(cls, **kwargs) -> object:
        """
        Crea un nuevo registro de sitio histórico y registra el evento en el historial.

        Args:
            **kwargs: Atributos del sitio histórico a crear. Puede incluir `user_id`.

        Returns:
            object: Instancia creada de `HistoricSite`.
        """
        from src.core.models.HistorialSitio import SiteHistory

        instance = super().crear(**kwargs)

        if "user_id" in kwargs:
            instance.user_id = kwargs.pop("user_id")

        SiteHistory.crear(sitio=instance, user_id=instance.user_id, tipo="CREATE")
        return instance

    def update(self, **kwargs) -> object:
        """
        Actualiza los campos del sitio histórico y registra el tipo de cambio en el historial.

        Args:
            **kwargs: Campos a actualizar. Puede incluir `user_id`.

        Returns:
            object: Instancia actualizada de `HistoricSite`.
        """
        from src.core.models.HistorialSitio import SiteHistory

        if "user_id" in kwargs:
            self.user_id = kwargs.pop("user_id")

        changes = {
            key: value for key, value in kwargs.items() if getattr(self, key) != value
        }
        instance = super().update(**kwargs)

        keys = [
            "nombre",
            "descripcion_breve",
            "descripcion_completa",
            "ciudad",
            "provincia",
            "latitud",
            "longitud",
            "estado_conservacion",
            "anio_inauguracion",
            "categoria",
        ]

        if "visible" in changes:
            SiteHistory.crear(sitio=self, user_id=self.user_id, tipo="STATE_CHANGE")
        if any(key in changes for key in keys):
            SiteHistory.crear(sitio=self, user_id=self.user_id, tipo="UPDATE")
        if "etiquetas" in changes:
            SiteHistory.crear(sitio=self, user_id=self.user_id, tipo="TAG_CHANGE")

        return instance

    def borrado_logico(self, **kwargs) -> object:
        """
        Realiza el borrado lógico del sitio (no se elimina físicamente) y
        registra el evento en el historial.

        Args:
            **kwargs: Puede incluir `user_id` del usuario que realiza la acción.

        Returns:
            object: Instancia actualizada con `deleted=True`.
        """
        from src.core.models.HistorialSitio import SiteHistory

        if "user_id" in kwargs:
            self.user_id = kwargs.pop("user_id")

        super().borrado_logico()

        SiteHistory.crear(sitio=self, user_id=self.user_id, tipo="DELETE")

    @property
    def lat(self) -> float:
        """Devuelve la latitud del sitio histórico."""
        if self.location:
            punto = to_shape(self.location)
            return punto.y
        return None

    @property
    def long(self) -> float:
        """Devuelve la longitud del sitio histórico."""
        if self.location:
            punto = to_shape(self.location)
            return punto.x
        return None

    @classmethod
    def buscar_paginado(cls, args, page=1, per_page=25, order_by="creado", order="desc"):
        """
        Aplica filtros de búsqueda sobre los sitios históricos, excluyendo los borrados,
        y devuelve los resultados paginados.
        """
        q = cls.query.filter(cls.deleted.is_(False))
        texto = args.get("texto")
        nombre = args.get("nombre")
        ciudad = args.get("ciudad")
        provincia = args.get("provincia")
        categoria = args.get("categoria")
        estado    = args.get("estado")
        visible   = args.get("visible")
        etiquetas_id = args.getlist("etiquetas")
        lat = args.get("lat")
        long = args.get("long")
        radius = args.get("radius")

        if texto:
            q = q.filter(
                or_(
                    cls.nombre.ilike(f"%{texto.strip()}%"),
                    cls.ciudad.ilike(f"%{texto.strip()}%"),
                    cls.provincia.ilike(f"%{texto.strip()}%"),
                    cls.categoria.ilike(f"%{texto.strip()}%"),
                    cls.descripcion_breve.ilike(f"%{texto.strip()}%"),
                    cls.descripcion_completa.ilike(f"%{texto.strip()}%"),
                )
            )
        if nombre:
            q = q.filter(cls.nombre.ilike(f"%{nombre.strip()}%"))
        if ciudad:
            q = q.filter(cls.ciudad.ilike(f"%{ciudad.strip()}%"))
        if provincia:
            q = q.filter(cls.provincia.ilike(f"%{provincia.strip()}%"))
        if categoria:
            q = q.filter(cls.categoria.ilike(f"%{categoria.strip()}%"))
        if estado:
            q = q.filter_by(estado_conservacion=estado.strip())
        if visible in ("0", "1"):
            q = q.filter_by(visible=(visible == "1"))
        if etiquetas_id:
            q = q.filter(cls.etiquetas.any(Tag.id.in_(etiquetas_id)))

        # --------- filtro por mapa ---------
        if lat is not None and long is not None and radius:
            center = geoelements.WKTElement(f"POINT({long} {lat})", srid=4326)
            radius_m = float(radius) * 1000.0

            q = q.filter(
                ST_DWithin(
                    HistoricSite.location.cast(Geography),
                    center,
                    radius_m
                )
            )
        


        ## Esta ranciada es para calcular la puntuacion media durante la query
        ## SERIA MUCHO mas facil grabarla y actualizarla cada vez que hay un review nuevo, pero bueh
        if order_by == "rating":
            items = q.all()

            items.sort(key=lambda x: x.get_puntuacion_media(x.id) or 0, reverse=True)

            total = len(items)
            start = (page - 1) * per_page
            end = start + per_page
            paginated_items = items[start:end]

            class SimplePagination:
                def __init__(self, items, total, page, per_page):
                    self.items = items
                    self.total = total
                    self.page = page
                    self.per_page = per_page
                    self.pages = (total + per_page - 1) // per_page

            return SimplePagination(
                items=paginated_items,
                total=total,
                page=page,
                per_page=per_page,
            )
        
        else:
            if order_by:
                if order_by not in cls.__table__.columns:
                    ## Mapear valor de filtro a atributos de clase
                    order_by = cls.map_param_name(order_by)
                q = q.order_by(getattr(cls, order_by).desc() if order == "desc" else getattr(cls, order_by).asc())
            return q.paginate(page=page, per_page=per_page, error_out=False)

    @classmethod
    def map_param_name(self, name):
        dict = {"name": "nombre", "city": "ciudad", "province": "provincia", "category": "categoria", "text": "texto",}
        if name in dict:
            return dict[name]
        ## Defaultear a creado si no se puede resolver el filtro
        return "creado"
    
    @classmethod
    def buscar_filtrado(cls, args):
        """
        Devuelve una consulta (sin paginar) con los filtros aplicados sobre sitios no borrados.
        Acepta tanto 'tags' como 'etiquetas' como nombre de parámetro.
        """
        from src.core.models.Tag import Tag

        q = cls.query.filter(cls.deleted.is_(False))

        # ---- filtros existentes ----
        if args.get("nombre"):
            q = q.filter(cls.nombre.ilike(f"%{args['nombre'].strip()}%"))
        if args.get("ciudad"):
            q = q.filter_by(ciudad=args["ciudad"].strip())
        if args.get("provincia"):
            q = q.filter_by(provincia=args["provincia"].strip())
        if args.get("categoria"):
            q = q.filter_by(categoria=args["categoria"].strip())
        if args.get("estado"):
            q = q.filter_by(estado_conservacion=args["estado"].strip())
        if args.get("visible") in ("0", "1"):
            q = q.filter_by(visible=(args["visible"] == "1"))

        # ---- filtro por etiquetas/tags ----
        tag_ids = None

        if hasattr(args, "getlist"):
            tag_ids = args.getlist("etiquetas") or args.getlist("tags")
        else:
            tag_ids = args.get("etiquetas") or args.get("tags")

        if tag_ids:
            try:
                tag_ids = [int(t) for t in tag_ids if t]
                if tag_ids:
                    q = q.join(cls.etiquetas).filter(Tag.id.in_(tag_ids)).distinct()
            except Exception as e:
                print(f"[buscar_filtrado] Error filtrando por etiquetas/tags: {e}")

        return q.order_by(cls.creado.desc())

    def get_historial(self, **kwargs):
        """
        Obtiene el historial de cambios asociados al sitio.

        Returns:
            list[SiteHistory]: Lista de entradas del historial del sitio, ordenadas por fecha descendente.
        """
        from src.core.models.HistorialSitio import SiteHistory
        from src.core.models.User import User

        user_email = None
        if "user" in kwargs:
            user_email = kwargs.pop("user")

        query = db.session.query(SiteHistory).filter(SiteHistory.sitio_id == self.id)

        if "fecha_desde" in kwargs and kwargs["fecha_desde"]:
            query = query.filter(SiteHistory.creado >= kwargs.pop("fecha_desde"))

        if "fecha_hasta" in kwargs and kwargs["fecha_hasta"]:
            query = query.filter(SiteHistory.creado <= kwargs.pop("fecha_hasta"))

        if user_email:
            query = query.join(User).filter(User.email.ilike(f"%{user_email}%"))

        for key, value in kwargs.items():
            if value is not None and value != "":
                column = getattr(SiteHistory, key, None)
                if column is not None:
                    if isinstance(value, str):
                        query = query.filter(column.ilike(f"%{value}%"))
                    else:
                        query = query.filter(column == value)

        # Apply ordering and return
        query = query.order_by(getattr(getattr(SiteHistory, "creado"), "desc")())
        return query.all()

    def add_review(self, rating, comment):
        """
        Agrega una reseña al sitio histórico.

        Args:
            rating (int): Puntaje de la reseña (1-5).
            comment (str): Comentario de la reseña.

        Returns:
            SiteReview: Instancia de la reseña creada.
        """
        from src.core.models.SiteReview import SiteReview

        return SiteReview.crear(site_id=self.id, rating=rating, comment=comment)

    def get_reviews(self, page=1, per_page=25, estado="Aprobada"):
        """
        Obtiene las reseñas del sitio histórico.

        Args:
            page (int): Número de página actual.
            per_page (int): Cantidad de resultados por página.
            estado (str): Estado de las reseñas a filtrar. Por defecto "Aprobada" para API pública.

        Returns:
            list: lista de objetos `SiteReview` ordenados por fecha de creación descendente.
        """
        from src.core.models.SiteReview import SiteReview

        # Para la API pública, solo mostrar reseñas aprobadas
        if estado:
            reviews = (
                SiteReview.query.filter_by(site_id=self.id, estado=estado)
                .order_by(SiteReview.creado.desc())
                .paginate(page=page, per_page=per_page, error_out=False)
            )
        else:
            # Si no se especifica estado, mostrar todas (para admin)
            reviews = SiteReview.listar_todos(
                site_id=self.id, paginate=True, page=page, per_page=per_page
            )

        return reviews

    def visit_count(self):
        """
        Incrementa el conteo de visitas del sitio en 1.

        No devuelve nada, solo modifica el objeto en la base de datos.
        """
        self.visits += 1
        db.session.commit()

    def get_site_by_location(lat, lon, radius):
        """
        Obtiene los sitios históricos dentro de un radio específico de una ubicación dada.

        Args:
            lat (float): Latitud del punto central.
            lon (float): Longitud del punto central.
            radius (float): Radio en metros.

        Returns:
            list: Lista de objetos `HistoricSite` dentro del radio especificado.
        """
        center = geoelements.WKTElement(f"POINT({lon} {lat})", srid=4326)

        sites = HistoricSite.query.filter(
            ST_DWithin(HistoricSite.location.cast(Geography), center, radius)
        ).all()
        return sites

    @classmethod
    def get_mas_visitados(cls, limit=5):
        """
        Obtiene los sitios más visitados ordenados por cantidad de visitas descendente.

        Args:
            limit (int): Cantidad máxima de sitios a retornar. Por defecto 5.

        Returns:
            list: Lista de objetos `HistoricSite` ordenados por visitas descendente.
        """
        return (
            cls.query.filter_by(deleted=False, visible=True)
            .order_by(cls.visits.desc())
            .limit(limit)
            .all()
        )

    @classmethod
    def get_puntuacion_media(cls, site_id):
        """
        Calcula la puntuación media de las reseñas asociadas a un sitio histórico.

        Args:
            site_id (int): ID del sitio histórico.

        Returns:
            float: Puntuación media de las reseñas. Retorna 0 si no hay reseñas.
        """
        from src.core.models.SiteReview import SiteReview

        reviews = SiteReview.buscar_por(site_id=site_id, estado="Aprobada")
        if not reviews:
            return 0.0
        total_rating = sum(review.rating for review in reviews)
        return total_rating / len(reviews)

    @classmethod
    def get_mejores_puntuados(cls, limit=5):
        """
        Obtiene los sitios históricos con mejor puntuación media en sus reseñas.

        Args:
            limit (int): Cantidad máxima de sitios a retornar. Por defecto 5.

        Returns:
            list: Lista de tuplas (HistoricSite, puntuacion_media) ordenadas por puntuación descendente.
        """
        from src.core.models.SiteReview import SiteReview

        sites = cls.query.filter_by(deleted=False, visible=True).all()
        sites_with_ratings = [
            (site, cls.get_puntuacion_media(site.id)) for site in sites
        ]
        # Ordenar por puntuación media descendente y limitar resultados
        sites_with_ratings.sort(key=lambda x: x[1], reverse=True)
        return sites_with_ratings[:limit]

    @classmethod
    def get_mas_nuevos(cls, limit=5):
        """
        Obtiene los sitios históricos más recientemente creados.

        Args:
            limit (int): Cantidad máxima de sitios a retornar. Por defecto 5.

        Returns:
            list: Lista de objetos `HistoricSite` ordenados por fecha de creación descendente.
        """
        return (
            cls.query.filter_by(deleted=False, visible=True)
            .order_by(cls.creado.desc())
            .limit(limit)
            .all()
        )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "city": self.city,
            "province": self.province,
            "country": self.country,
            "description": self.description,
            "short_description": self.short_description,
            "state_of_conservation": self.state_of_conservation,
            "category": self.category,
            "lat": self.lat,
            "long": self.long,
            "tags": self.tags,
            # Portada
            "imagen": self.imagen,
            # Galería completa (viene del backref "imagenes")
            "imagenes": [
                {
                    "id": img.id,
                    "image_path": img.image_path,
                    "titulo": img.titulo,
                    "descripcion": img.descripcion,
                    "es_portada": img.es_portada,
                    "orden": img.orden,
                }
                for img in self.imagenes
            ],
        }
