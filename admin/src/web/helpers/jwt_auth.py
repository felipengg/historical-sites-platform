"""Utilidades para manejo de JWT tokens"""

import os
from datetime import datetime, timedelta
import jwt
from functools import wraps
from flask import request, jsonify


def generate_jwt_token(user_id, email):
    """Genera un token JWT para un usuario"""
    payload = {
        "user_id": user_id,
        "email": email,
        "exp": datetime.utcnow() + timedelta(days=7),  # Token válido por 7 días
        "iat": datetime.utcnow(),
    }

    secret_key = os.environ.get("JWT_SECRET_KEY")
    if not secret_key:
        raise ValueError("JWT_SECRET_KEY no está configurada")

    token = jwt.encode(payload, secret_key, algorithm="HS256")
    return token


def decode_jwt_token(token):
    """Decodifica un token JWT"""
    try:
        secret_key = os.environ.get("JWT_SECRET_KEY")
        if not secret_key:
            raise ValueError("JWT_SECRET_KEY no está configurada")

        payload = jwt.decode(token, secret_key, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        return None  # Token expirado
    except jwt.InvalidTokenError:
        return None  # Token inválido


def jwt_required(f):
    """Decorador para proteger rutas que requieren autenticación"""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None

        # Buscar token en header Authorization
        if "Authorization" in request.headers:
            auth_header = request.headers["Authorization"]
            try:
                token = auth_header.split(" ")[1]  # "Bearer TOKEN"
            except IndexError:
                return jsonify({"error": "Token mal formado"}), 401

        if not token:
            return jsonify({"error": "Token no proporcionado"}), 401

        # Decodificar token
        payload = decode_jwt_token(token)
        if not payload:
            return jsonify({"error": "Token inválido o expirado"}), 401

        # Agregar información del usuario al contexto
        request.current_user = payload

        return f(*args, **kwargs)

    return decorated_function


def optional_jwt(f):
    """Decorador para rutas que pueden funcionar con o sin autenticación"""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        request.current_user = None

        if "Authorization" in request.headers:
            auth_header = request.headers["Authorization"]
            try:
                token = auth_header.split(" ")[1]
                payload = decode_jwt_token(token)
                if payload:
                    request.current_user = payload
            except (IndexError, Exception):
                pass  # Si falla, continuar sin usuario autenticado

        return f(*args, **kwargs)

    return decorated_function
