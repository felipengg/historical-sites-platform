from flask import (
    Blueprint,
    request,
    render_template,
    redirect,
    url_for,
    flash,
    abort,
    jsonify,
    session,
)
from src.core.models.FeatureFlags import FeatureFlag
from src.core.models.User import User
from src.core.db import db
from src.web.controllers.auth import login_required, super_admin_required

bp = Blueprint("flags", __name__, url_prefix="/flags")


# ---------- Rutas ----------
@bp.route("/", methods=["GET"])
@super_admin_required
def index():
    """Lista todas las feature flags con sus estados"""
    try:
        flags = FeatureFlag.listar_todos()
        user_list = User.buscar_por(id=session["user_id"])
        user = user_list[0] if user_list else None
        return render_template("flags/index.html", flags=flags, user=user)
    except Exception as e:
        flash(f"Error al cargar las flags: {str(e)}", "error")
        return render_template("flags/index.html", flags=[])


@bp.route("/<int:flag_id>/toggle", methods=["POST"])
@super_admin_required
def toggle(flag_id):
    """Activa o desactiva una feature flag"""
    try:
        # Buscar la flag
        flag_list = FeatureFlag.buscar_por(id=flag_id)
        if not flag_list:
            if request.is_json:
                return jsonify({"success": False, "error": "Flag no encontrada"}), 404
            flash("Flag no encontrada", "error")
            return redirect(url_for("flags.index"))

        flag = flag_list[0]

        # Si es la flag de mantenimiento, verificar que sea super admin
        if flag.nombre == "admin_maintenance_mode":
            user_list = User.buscar_por(id=session["user_id"])
            if not (user_list and user_list[0].es_super_admin):
                if request.is_json:
                    return (
                        jsonify(
                            {
                                "success": False,
                                "message": "Solo super administradores pueden modificar el modo mantenimiento",
                            }
                        ),
                        403,
                    )
                flash(
                    "Solo super administradores pueden modificar el modo mantenimiento",
                    "error",
                )
                return redirect(url_for("flags.index"))

        # Obtener el nuevo estado deseado del request JSON
        data = request.get_json() if request.is_json else {}
        new_state = data.get("estado", not flag.esta_activa)
        
        # Preparar datos para actualizar
        update_data = {"esta_activa": new_state}
        
        # Si es portal_maintenance_mode y se está activando, validar y guardar mensaje
        if flag.nombre == "portal_maintenance_mode" and new_state:
            mensaje = data.get("mensaje_mantenimiento", "").strip()
            if not mensaje:
                if request.is_json:
                    return jsonify({
                        "success": False, 
                        "error": "Debe proporcionar un mensaje de mantenimiento"
                    }), 400
                flash("Debe proporcionar un mensaje de mantenimiento", "error")
                return redirect(url_for("flags.index"))
            if len(mensaje) > 100:
                if request.is_json:
                    return jsonify({
                        "success": False,
                        "error": "El mensaje de mantenimiento no puede exceder los 100 caracteres"
                    }), 400
                flash("El mensaje de mantenimiento no puede exceder los 100 caracteres", "error")
                return redirect(url_for("flags.index"))
            update_data["mensaje_mantenimiento"] = mensaje
        
        # Actualizar la flag
        flag.update(**update_data)

        message = f"Flag '{flag.nombre}' {'activada' if new_state else 'desactivada'}"

        # Responder según el tipo de request
        if request.is_json:
            return jsonify(
                {
                    "success": True,
                    "message": message,
                    "flag_id": flag_id,
                    "new_state": new_state,
                }
            )
        else:
            flash(message, "success")
            return redirect(url_for("flags.index"))

    except Exception as e:
        error_msg = f"Error al cambiar estado de la flag: {str(e)}"
        if request.is_json:
            return jsonify({"success": False, "error": error_msg}), 500
        flash(error_msg, "error")
        return redirect(url_for("flags.index"))


@bp.route("/toggle_maintenance", methods=["POST"])
@super_admin_required
def toggle_maintenance():
    """Toggle específico para la flag de mantenimiento con mensaje"""
    try:
        maintenance_flag = FeatureFlag.get_maintenance_mode()
        action = request.json.get("action")

        if action == "activate":
            mensaje = request.json.get("mensaje_mantenimiento")
            if not mensaje or not mensaje.strip():
                return (
                    jsonify(
                        {
                            "success": False,
                            "error": "Debe proporcionar un mensaje de mantenimiento",
                        }
                    ),
                    400,
                )
            if len(mensaje.strip()) > 100:
                return (
                    jsonify(
                        {
                            "success": False,
                            "error": "El mensaje de mantenimiento no puede exceder los 100 caracteres",
                        }
                    ),
                    400,
                )

            if maintenance_flag:
                maintenance_flag.update(
                    esta_activa=True, mensaje_mantenimiento=mensaje.strip()
                )
            else:
                FeatureFlag.crear(
                    nombre="admin_maintenance_mode",
                    descripcion="Modo de mantenimiento del sistema",
                    esta_activa=True,
                    mensaje_mantenimiento=mensaje.strip(),
                )

            return jsonify(
                {
                    "success": True,
                    "message": "Modo mantenimiento activado",
                    "new_state": True,
                }
            )

        elif action == "deactivate":
            if maintenance_flag:
                maintenance_flag.update(esta_activa=False)
                return jsonify(
                    {
                        "success": True,
                        "message": "Modo mantenimiento desactivado",
                        "new_state": False,
                    }
                )
            else:
                return (
                    jsonify(
                        {
                            "success": False,
                            "error": "Flag de mantenimiento no encontrada",
                        }
                    ),
                    404,
                )

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@bp.route("/maintenance", methods=["GET", "POST"])
@super_admin_required
def maintenance_settings():
    """Configurar el modo mantenimiento"""
    maintenance_flag = FeatureFlag.get_maintenance_mode()

    if request.method == "POST":
        action = request.form.get("action")

        if action == "activate":
            mensaje = request.form.get("mensaje_mantenimiento")
            if not mensaje or mensaje.strip() == "":
                flash("Debe proporcionar un mensaje de mantenimiento", "error")
            elif len(mensaje) > 30:
                flash(
                    "El mensaje de mantenimiento no puede exceder los 30 caracteres",
                    "error",
                )
            else:
                if maintenance_flag:
                    maintenance_flag.update(
                        esta_activa=True, mensaje_mantenimiento=mensaje
                    )
                else:
                    FeatureFlag.crear(
                        nombre="admin_maintenance_mode",
                        descripcion="Modo de mantenimiento del sistema",
                        esta_activa=True,
                        mensaje_mantenimiento=mensaje,
                    )
                flash("Modo mantenimiento activado", "success")

        elif action == "deactivate":
            if maintenance_flag:
                maintenance_flag.update(esta_activa=False)
                flash("Modo mantenimiento desactivado", "success")

        return redirect(url_for("flags.maintenance_settings"))

    return render_template("flags/maintenance.html", maintenance_flag=maintenance_flag)
