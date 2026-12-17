import unicodedata
from src.core.db import db
from src.core.models.Base import BaseModel


def slugify_unicode(value: str) -> str:
    """
    Convierte una cadena de texto en un *slug* amigable para URLs.
    Normaliza caracteres Unicode (por ejemplo, tildes o eñes),
    los transforma a ASCII y reemplaza los espacios por guiones medios.
    """
    value = (
        unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    )
    return value.lower().replace(" ", "-")


site_tags = db.Table(
    "site_tags",
    db.Column(
        "site_id", db.Integer, db.ForeignKey("historic_sites.id"), primary_key=True
    ),
    db.Column("tag_id", db.Integer, db.ForeignKey("tags.id"), primary_key=True),
)
"""Tabla intermedia que implementa la relación muchos-a-muchos entre `HistoricSite` y `Tag`."""


class Tag(BaseModel):
    """
    Modelo que representa una etiqueta (Tag) asociada a sitios históricos.
    Las etiquetas permiten categorizar o agrupar sitios por temas, tipos o características.
    Cada tag tiene un nombre único y un slug derivado automáticamente del nombre.
    """

    __tablename__ = "tags"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    slug = db.Column(db.String(60), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    sitios = db.relationship(
        "HistoricSite", secondary="site_tags", back_populates="etiquetas"
    )

    def __init__(self, nombre):
        if not (3 <= len(nombre) <= 50):
            raise ValueError("El nombre del tag debe tener entre 3 y 50 caracteres")
        self.nombre = nombre
        self.slug = slugify_unicode(nombre)

    def save(self):
        """
        Guarda el tag en la base de datos.
        Si ya existe un tag con el mismo nombre (sin distinguir mayúsculas/minúsculas),
        se lanza un error.
        """
        exists = Tag.query.filter(
            db.func.lower(Tag.nombre) == self.nombre.lower()
        ).first()
        if exists and exists.id != self.id:
            raise ValueError("Ya existe un tag con ese nombre")
        db.session.add(self)
        db.session.commit()

    def delete(self):
        """
        Elimina el tag de la base de datos, siempre que no esté asignado a ningún sitio.
        """
        if self.sitios:
            raise ValueError("No se puede eliminar un tag asignado a un sitio.")
        db.session.delete(self)
        db.session.commit()

    @classmethod
    def crear(cls, nombre):
        """
        Crea y guarda un nuevo tag en la base de datos.
        """
        tag = cls(nombre=nombre)
        tag.save()
        return tag

    @classmethod
    def get_by_id(cls, id):
        """
        Devuelve un tag por su ID o lanza 404 si no existe.
        """
        return cls.query.get_or_404(id)

    @classmethod
    def buscar(cls, q=None, order="nombre", page=1, per_page=25):
        """
        Devuelve los tags filtrados y ordenados según los parámetros.
        """
        query = cls.query
        if q:
            query = query.filter(cls.nombre.ilike(f"%{q}%"))

        if order == "nombre":
            query = query.order_by(cls.nombre.asc())
        elif order == "created_at":
            query = query.order_by(cls.created_at.desc())

        return query.paginate(page=page, per_page=per_page)

    @classmethod
    def map_to_id(cls, tag_names) -> list:
        """
        Devuelve los IDs de los tags que coinciden con los slugs dados.
        """
        tags = cls.query.filter(cls.slug.in_(tag_names)).all()
        return [(tag.id) for tag in tags]
    
    @classmethod
    def map_to_name(cls, tag_ids) -> list:
        """
        Devuelve los nombres de los tags que coinciden con los IDs dados.
        """
        tags = cls.query.filter(cls.id.in_(tag_ids)).all()
        return [tag.nombre for tag in tags]
