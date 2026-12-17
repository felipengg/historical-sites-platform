# src/core/models/HistoricSite.py
from src.core.db import db
from src.core.models.Base import BaseModel
from sqlalchemy.ext.hybrid import hybrid_property

change_type = {
    "CREATE": "Creación",
    "UPDATE": "Modificación",
    "DELETE": "Eliminación",
    "STATE_CHANGE": "Cambio de Estado",
    "TAG_CHANGE": "Cambio de Etiqueta",
}


class SiteHistory(BaseModel):
    """
    Modelo que representa el historial de cambios realizados sobre un sitio histórico.

    Cada registro documenta una acción (creación, actualización, eliminación,
    cambio de estado o cambio de etiquetas) junto con el usuario responsable
    y la fecha en que se realizó.
    """

    __tablename__ = "historial"
    __paginates__ = True

    from src.core.models.SitioHistorico import HistoricSite

    sitio_id = db.Column(db.Integer, db.ForeignKey("historic_sites.id"), nullable=False)
    sitio = db.relationship("HistoricSite", backref="historial")

    from src.core.models.User import User

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    user = db.relationship("User", backref="historial")

    tipo = db.Column(db.String(20), nullable=False)

    @hybrid_property
    def tipo_string(self):
        """
        Retorna la descripción legible del tipo de cambio realizado.

        Returns:
            str: Descripción del tipo de acción (por ejemplo, "Creación", "Actualización").
        """
        return change_type[self.tipo]

    def __repr__(self):
        """
        Retorna una representación legible del registro de historial.

        Returns:
            str: Representación con nombre del sitio, usuario, tipo de cambio y fecha.
        """
        return f"Sitio: {self.sitio.nombre}, Usuario: {self.user.email}, Tipo: {self.tipo}, Fecha: {self.creado}"
