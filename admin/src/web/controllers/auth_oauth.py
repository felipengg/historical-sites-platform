"""Controlador de autenticación con Google OAuth"""

import os
from flask import Blueprint, redirect, request, jsonify, session, url_for
from authlib.integrations.flask_client import OAuth
from src.core.models.oauth_user import OAuthUser
from src.web.helpers.jwt_auth import generate_jwt_token


auth_bp = Blueprint("auth_oauth", __name__, url_prefix="/api/auth")

# Configurar OAuth
oauth = OAuth()


def init_oauth(app):
    """Inicializar OAuth con la aplicación Flask"""
    oauth.init_app(app)

    # Registrar cliente de Google
    oauth.register(
        name="google",
        client_id=os.environ.get("GOOGLE_CLIENT_ID"),
        client_secret=os.environ.get("GOOGLE_CLIENT_SECRET"),
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile"},
    )


@auth_bp.route("/google/login", methods=["GET"])
def google_login():
    """Inicia el proceso de autenticación con Google"""
    # Guardar URL de origen del frontend para redirección final
    frontend_url = request.args.get("frontend_url")
    
    if not frontend_url:
        # Si no se proporciona frontend_url, intentar detectarla del referer o usar default
        frontend_url = request.headers.get("Referer", "http://localhost:5173").rstrip("/")
        if "/auth" in frontend_url:
            frontend_url = frontend_url.split("/auth")[0]
    
    session["frontend_url"] = frontend_url
    
    # Construir redirect_uri dinámicamente basado en la URL actual del request
    # Esto asegura que funcione tanto en desarrollo como producción
    redirect_uri = request.args.get("redirect_uri")
    if not redirect_uri:
        # Usar la URL base del request actual para construir el callback
        scheme = request.headers.get("X-Forwarded-Proto", request.scheme)
        host = request.headers.get("X-Forwarded-Host", request.host)
        redirect_uri = f"{scheme}://{host}/api/auth/google/callback"
    
    print(f"Google OAuth - Frontend URL: {frontend_url}")
    print(f"Google OAuth - Redirect URI: {redirect_uri}")

    return oauth.google.authorize_redirect(redirect_uri)


@auth_bp.route("/google/callback", methods=["GET"])
def google_callback():
    """Callback de Google OAuth"""
    try:
        # Obtener token de Google
        token = oauth.google.authorize_access_token()

        # Obtener información del usuario
        user_info = token.get("userinfo")

        if not user_info:
            return jsonify({"error": "No se pudo obtener información del usuario"}), 400

        # Crear o actualizar usuario
        user = OAuthUser.get_or_create(
            google_id=user_info["sub"],
            email=user_info["email"],
            name=user_info.get("name"),
            picture=user_info.get("picture"),
        )

        # Generar JWT token
        jwt_token = generate_jwt_token(user.id, user.email)

        # Obtener URL del frontend
        frontend_url = session.get("frontend_url", "http://localhost:5173")

        # Redirigir al frontend con el token
        return redirect(f"{frontend_url}/auth/callback?token={jwt_token}")

    except Exception as e:
        print(f"Error en callback de Google: {e}")
        frontend_url = session.get("frontend_url", "http://localhost:5173")
        return redirect(f"{frontend_url}/auth/error?message=Error en autenticación")


@auth_bp.route("/me", methods=["GET"])
def get_current_user():
    """Obtiene la información del usuario autenticado"""
    from src.web.helpers.jwt_auth import jwt_required

    @jwt_required
    def inner():
        user_id = request.current_user["user_id"]
        user = OAuthUser.query.get(user_id)

        if not user:
            return jsonify({"error": "Usuario no encontrado"}), 404

        return jsonify(user.to_dict())

    return inner()


@auth_bp.route("/logout", methods=["POST"])
def logout():
    """Logout del usuario (en el cliente simplemente elimina el token)"""
    return jsonify({"message": "Logout exitoso"})


def init_app(app):
    """Registrar blueprint y configurar OAuth"""
    init_oauth(app)
    app.register_blueprint(auth_bp)
