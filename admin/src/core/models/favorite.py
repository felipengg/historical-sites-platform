"""Modelo para favoritos de usuarios"""

from src.core.db import db
from src.core.models.Base import BaseModel



class Favorite(BaseModel):
    """Favoritos de usuarios OAuth"""

    __tablename__ = "favorites"

    oauth_user_id = db.Column(
        db.Integer, db.ForeignKey("oauth_users.id"), nullable=False
    )

    from src.core.models.SitioHistorico import HistoricSite

    site_id = db.Column(db.Integer, db.ForeignKey(HistoricSite.id), nullable=False)

    created_at = db.Column(
        db.DateTime, nullable=False, default=db.func.current_timestamp()
    )
    # Relaciones
    oauth_user = db.relationship("OAuthUser", back_populates="favorites")
    site = db.relationship("HistoricSite", backref="favorites")

    # Índice único para evitar duplicados
    __table_args__ = (
        db.UniqueConstraint(
            "oauth_user_id", "site_id", name="unique_user_site_favorite"
        ),
    )

    def __repr__(self):
        return f"<Favorite user_id={self.oauth_user_id}, site_id={self.site_id}>"
