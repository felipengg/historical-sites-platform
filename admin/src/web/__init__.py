from flask import Flask, render_template
from src.web.handlers import error
from flask_session import Session
from src.core.db import initialize_db, reset_db, seed, load_data, db
from src.web.controllers.auth import protect_blueprint
from flask_cors import CORS
from src.web.controllers import tags
from src.core.models.Tag import Tag
from src.web.storage import storage
from src.web.utils.minio_urls import get_presigned_url

session = Session()


def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)
    app.jinja_env.date_format = "%d-%m-%Y"

    CORS(app)

    # Configuración
    from src.web.config import config

    app.config.from_object(config[env])

    # Inicializar storage
    storage.init_app(app)

    # Inicializar DB
    initialize_db(app, env)

    # Configurar CORS
    CORS(app, resources=app.config.get("CORS_RESOURCES", {}), supports_credentials=True)

    # Blueprints
    app.register_blueprint(tags.bp)

    @app.route("/")
    def home():
        from flask import session, redirect, url_for

        if "user_id" not in session:
            return redirect(url_for("auth.login"))
        return render_template("home.html")

    # Importar dentro de la función para evitar importaciones circulares
    from src.web.controllers.auth import bp as auth_bp
    from src.web.controllers.users import bp as users_bp
    from src.web.controllers.Flags import bp as flags_bp
    from src.web.controllers.historic_sites import bp as sites_bp
    from src.web.controllers.api import bp as api_bp
    from src.web.controllers.reviews import bp as reviews_bp
    from src.web.controllers import auth_oauth

    # Registrar blueprints protegidos
    app.register_blueprint(auth_bp)
    app.register_blueprint(protect_blueprint(users_bp))
    app.register_blueprint(protect_blueprint(flags_bp))
    app.register_blueprint(protect_blueprint(sites_bp))
    app.register_blueprint(protect_blueprint(reviews_bp))

    # API pública (no proteger, usa JWT)
    app.register_blueprint(api_bp)

    # Registrar OAuth
    auth_oauth.init_app(app)

    # Errores
    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_server_error)

    # Jinja globals
    from src.web.controllers.auth import is_authenticated, has_permission

    app.jinja_env.globals["is_authenticated"] = is_authenticated
    app.jinja_env.globals["has_permission"] = has_permission
    app.jinja_env.globals["get_presigned_url"] = get_presigned_url

    # Context processor para mostrar tags en layout
    @app.context_processor
    def inject_tags():
        try:
            tags = Tag.query.order_by(Tag.nombre.asc()).all()
        except Exception:
            tags = []
        return dict(all_tags=tags)

    # Comandos CLI
    @app.cli.command("reset-db")
    def db_reset():
        reset_db()
        print(
            "Base de datos reiniciada. Ejecute 'flask seed-db' o 'flask load-db-data' si lo necesita."
        )

    @app.cli.command("seed-db")
    def db_examples():
        seed(app)
        print("Datos de ejemplo cargados")

    @app.cli.command("load-db-data")
    def db_data():
        load_data()
        print("Datos importantes cargados")

    return app
