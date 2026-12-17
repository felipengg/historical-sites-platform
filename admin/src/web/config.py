from os import environ, getenv
from dotenv import load_dotenv

load_dotenv()


class Config:
    TESTING = False
    FLASK_SESSION_TYPE = "filesystem"

    ## Por si falla algo de las env variables
    if environ.get("DEBUG_SHOW_ENV_KEYS") == "True":
        print("=== ALL ENVIRONMENT VARIABLES ===")
        for key, value in environ.items():
            print(f"{key}: {value}")

    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_size": 10,
        "pool_recycle": 60,
        "pool_pre_ping": True,
    }


class ProductionConfig(Config):
    ## Segun la practica, hay que hacer esto:
    ## SQLALCHEMY_ENGINES = { "default" : environ.get("DATABASE_URL") }
    ## Lo siguiente es consistente con la arquitectura actual. Depende de cómo encaremos la clase base para los modelos.

    MINIO_SERVER = environ.get("MINIO_SERVER")
    MINIO_ACCESS_KEY = environ.get("MINIO_ACCESS_KEY")
    MINIO_SECRET_KEY = environ.get("MINIO_SECRET_KEY")
    MINIO_SECURE = True
    MINIO_BUCKET = "grupo41"

    MINIO_AUTO_WIPE = getenv("MINIO_AUTO_WIPE", False)

    SECRET_KEY = environ.get(".ENV_SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = environ.get("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    ## Verificar en produccion
    CORS_RESOURCES = {
        r"/api/*": {
            "origins": ["https://grupo41.proyecto2025.linti.unlp.edu.ar"],
            "methods": ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"],
            "supports_credentials": True,
        }
    }
    CORS_ORIGINS = ["https://grupo41.proyecto2025.linti.unlp.edu.ar"]


class DevelopmentConfig(Config):
    MINIO_SERVER = getenv("MINIO_SERVER", "localhost:9000")
    MINIO_ACCESS_KEY = getenv("MINIO_ACCESS_KEY", "admin")
    MINIO_SECRET_KEY = getenv("MINIO_SECRET_KEY", "admin12345")
    MINIO_SECURE = False
    MINIO_BUCKET = getenv("MINIO_BUCKET", "sitios-historicos")

    MINIO_AUTO_WIPE = getenv("MINIO_AUTO_WIPE", True)

    SECRET_KEY = getenv("SECRET_KEY")
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = getenv("SQLALCHEMY_DATABASE_URI")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    CORS_RESOURCES = {
        r"/api/*": {
            "origins": ["http://localhost:5173", "http://127.0.0.1:5173"],
            "methods": ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"],
            "supports_credentials": True,
            "expose_headers": ["Content-Type", "Authorization"],
        }
    }
    CORS_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]


class TestingConfig(Config):
    TESTING = True


config = {
    "production": ProductionConfig,
    "development": DevelopmentConfig,
    "testing": TestingConfig,
}
