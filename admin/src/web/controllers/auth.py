from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from functools import wraps
from src.core.models.User import User
from src.core.models.FeatureFlags import FeatureFlag

bp = Blueprint("auth", __name__)


def is_authenticated():
    return session.get("user_id") is not None


def protect_blueprint(blueprint):
    """Aplica login_required a todas las rutas de un blueprint, excepto las de auth"""
    # No proteger las rutas de autenticación
    if blueprint.name == "auth":
        return blueprint

    for endpoint, view_func in blueprint.view_functions.items():
        blueprint.view_functions[endpoint] = login_required(view_func)
    return blueprint


def login_required(f):
    """Decorador para rutas que requieren autenticación"""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Verificar modo mantenimiento primero
        if FeatureFlag.is_maintenance_active():
            if "user_id" not in session:
                return redirect(url_for("auth.login"))

            # Verificar si el usuario es super admin
            user_list = User.buscar_por(id=session["user_id"])
            if not (user_list and user_list[0].es_super_admin):
                session.clear()
                return redirect(url_for("auth.login"))

        if "user_id" not in session:
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)

    return decorated_function


def permission_required(*required_permissions):
    """Decorador que requiere uno o más permisos específicos"""

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Verificar que esté autenticado
            if "user_id" not in session:
                return redirect(url_for("auth.login"))

            # Verificar modo mantenimiento (si aplica)
            if FeatureFlag.is_maintenance_active():
                user = User.buscar_por(id=session["user_id"])
                if not (user and user[0].es_super_admin):
                    session.clear()
                    return redirect(url_for("auth.login"))

            # Verificar permisos
            user_permissions = session.get("permissions", [])
            # Si tiene al menos uno de los permisos requeridos, permite acceso
            if not session.get("es_super_admin") and not any(
                perm in user_permissions for perm in required_permissions
            ):
                flash(f"Acceso denegado. No tienes permisos suficientes.", "error")
                return redirect(url_for("home"))

            return f(*args, **kwargs)

        return decorated_function

    return decorator


def super_admin_required(f):
    """Decorador para rutas que solo pueden acceder super admins"""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_authenticated():
            return redirect(url_for("auth.login"))
        if not session.get("es_super_admin"):
            flash(
                "Acceso denegado. Solo super administradores pueden acceder.", "error"
            )
            return redirect(url_for("home"))
        return f(*args, **kwargs)

    return decorated_function


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        try:
            if User.existe(email=email):
                user = User.get(email=email)
                # Verificamos si el usuario está activo
                if not user.activo:
                    return render_template("login.html", error="Usuario inactivo")

                # Validamos la contraseña usando hash
                if user.check_password(password):

                    # Verificar modo mantenimiento
                    if FeatureFlag.is_maintenance_active():
                        if not user.es_super_admin:
                            maintenance_msg = FeatureFlag.get_maintenance_message()
                            error_message = "Acceso denegado: Sistema en mantenimiento. Solo super administradores pueden acceder."
                            return render_template(
                                "login.html",
                                error=error_message,
                                maintenance_mode=True,
                                maintenance_message=maintenance_msg,
                            )

                    # Login exitoso
                    session["user_id"] = user.id
                    session["email"] = email
                    session["rol_id"] = user.rol
                    session["rol_name"] = user.rol_relacion.nombre
                    session["es_super_admin"] = user.es_super_admin
                    session["permissions"] = user.getPermissions()
                    session.permanent = True
                    print("Login exitoso")
                    return redirect(url_for("home"))
                else:
                    return render_template("login.html", error="Contraseña incorrecta")

            return render_template("login.html", error="Usuario no encontrado")
        except Exception as e:
            return render_template("login.html", error=str(e))

    # Obtener información de mantenimiento para mostrar en el template
    maintenance_active = FeatureFlag.is_maintenance_active()
    maintenance_message = (
        FeatureFlag.get_maintenance_message() if maintenance_active else None
    )

    return render_template(
        "login.html",
        maintenance_mode=maintenance_active,
        maintenance_message=maintenance_message,
    )


@bp.route("/logout", methods=["GET", "POST"])
def logout():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    session.clear()
    print("Sesion cerrada")
    return redirect(url_for("auth.logout_success"))


@bp.route("/logout_success")
def logout_success():
    return render_template("logout_success.html")


def has_permission(permission):
    """Verifica que el usuario tenga el permiso especificado"""
    return permission in session.get("permissions", [])
