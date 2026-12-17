"""Script para crear las tablas de OAuth"""

from src.core.database import db
from src.core.models.oauth_user import OAuthUser
from src.core.models.favorite import Favorite


def create_oauth_tables():
    """Crea las tablas de OAuth y favoritos"""
    # Crear tabla de usuarios OAuth
    db.create_all()
    print("Tablas de OAuth creadas exitosamente")


if __name__ == "__main__":
    from src.web import create_app

    app = create_app()

    with app.app_context():
        create_oauth_tables()
