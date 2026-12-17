"""Modelo para usuarios autenticados con OAuth (Google)"""

from datetime import datetime
from src.core.models.Base import BaseModel
from src.core.db import db


class OAuthUser(BaseModel):
    """Usuario externo autenticado con Google OAuth"""

    __tablename__ = "oauth_users"

    id = db.Column(db.Integer, primary_key=True)
    google_id = db.Column(db.String(255), unique=True, nullable=False, index=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    name = db.Column(db.String(255))
    picture = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    # Relaciones con otras entidades
    reviews = db.relationship("SiteReview", back_populates="oauth_user", lazy="dynamic")
    favorites = db.relationship("Favorite", back_populates="oauth_user", lazy="dynamic")

    def __repr__(self):
        return f"<OAuthUser {self.email}>"

    @classmethod
    def get_or_create(cls, google_id, email, name=None, picture=None):
        """Obtiene un usuario existente o crea uno nuevo"""
        user = cls.query.filter_by(google_id=google_id).first()

        if user:
            # Actualizar información si cambió
            user.email = email
            user.name = name
            user.picture = picture
            user.updated_at = datetime.now()
        else:
            # Crear nuevo usuario
            user = cls(google_id=google_id, email=email, name=name, picture=picture)
            db.session.add(user)

        db.session.commit()
        return user

    def to_dict(self):
        """Convierte el usuario a diccionario para JSON"""
        return {
            "id": self.id,
            "email": self.email,
            "name": self.name,
            "picture": self.picture,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def get_by_id(cls, user_id):
        """Obtiene un usuario por su ID"""
        return cls.query.get(user_id)

    def add_favorite(self, site_id):
        """Agrega un sitio a favoritos del usuario"""
        from src.core.models.favorite import Favorite

        # Verificar si ya existe
        existing = Favorite.query.filter_by(
            oauth_user_id=self.id, site_id=site_id
        ).first()
        if existing:
            return existing

        # Crear nuevo favorito
        favorite = Favorite(oauth_user_id=self.id, site_id=site_id)
        db.session.add(favorite)
        db.session.commit()
        return favorite

    def remove_favorite(self, site_id):
        """Remueve un sitio de favoritos del usuario"""
        from src.core.models.favorite import Favorite

        favorite = Favorite.query.filter_by(
            oauth_user_id=self.id, site_id=site_id
        ).first()
        if favorite:
            db.session.delete(favorite)
            db.session.commit()
            return True
        return False
    
    def get_favorites(self, page=1, per_page=25, order="desc"):
        """
        Devuelve los FAVORITOS (modelo Favorite) del usuario,
        con paginación y orden por fecha creada.
        """
        from src.core.models.favorite import Favorite

        query = Favorite.query.filter_by(oauth_user_id=self.id)

        # Orden por fecha del favorito
        if order == "asc":
            query = query.order_by(Favorite.created_at.asc())
        else:
            query = query.order_by(Favorite.created_at.desc())

        return query.paginate(page=page, per_page=per_page, error_out=False)

    def is_favorite(self, site_id):
        """Verifica si un sitio está en los favoritos del usuario"""
        from src.core.models.favorite import Favorite

        return (
            Favorite.query.filter_by(oauth_user_id=self.id, site_id=site_id).first()
            is not None
        )

    def create_review(self, site_id, rating, comment):
        """Crea una reseña para un sitio"""
        from src.core.models.SiteReview import SiteReview

        review = SiteReview(
            site_id=site_id, oauth_user_id=self.id, rating=rating, comment=comment
        )
        db.session.add(review)
        db.session.commit()
        return review
