from flask import Flask, render_template
from src.web.handlers import error
from src.core.db import db


def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)

    ## Configuracion
    from src.web.config import config

    app.config.from_object(config[env])

    ## Init SqlAlchemy
    db.init_app(app)
    ## Importar modelos para crear tablas
    from src.core.models.User import User

    @app.route("/")
    def home():
        return render_template("home.html")

    # Crear ejemplos si la tabla está vacía. Temporal para testeo
    # Limpiar bd para evitar problemas de compatibilidad despues de cambios en modelos. Todo temporal
    with app.app_context():
        db.drop_all()
        db.create_all()
        if db.session.query(User).count() == 0:
            demo_users = [
                User(
                    nombre="Alice",
                    apellido="Smith",
                    password="1234",
                    email="alice@example.com",
                    rol="admin",
                ),
                User(
                    nombre="Bob",
                    apellido="Jones",
                    password="1234",
                    email="bob@example.com",
                    rol="user",
                ),
                User(
                    nombre="Carol",
                    apellido="Danvers",
                    password="1234",
                    email="carol@example.com",
                    rol="user",
                ),
                User(
                    nombre="EJEMPLARDO",
                    apellido="God",
                    password="1234",
                    email="ejemplo@example.com",
                    rol="god",
                ),
            ]
            db.session.add_all(demo_users)
            db.session.commit()

    # Importar dentro de la funcion para evitar problemas de importación circular
    from src.web.controllers.users import bp as users_bp

    # Register blueprints
    app.register_blueprint(users_bp)

    # Register error handlers
    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_server_error)

    return app
