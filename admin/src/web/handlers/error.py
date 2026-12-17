from dataclasses import dataclass
from flask import render_template


@dataclass
class Error:
    code: int
    message: str
    description: str


def not_found(e):
    error = Error(
        code=404,
        message="pagina no encontrada",
        description="La página que buscas no existe o ha sido movida.",
    )
    return render_template("error.html", error=error), 404


def unauthorized(e):
    error = Error(
        code=401,
        message="no autorizado",
        description="No tienes permiso para acceder a esta página.",
    )
    return render_template("error.html", error=error), 401


def internal_server_error(e):
    error = Error(
        code=500,
        message="error interno del servidor",
        description="Ha ocurrido un error inesperado en el servidor.",
    )
    return render_template("error.html", error=error), 500
