from src.web.utils.users import _validate_site_form, _validate_site_edit_form
from src.core.models.User import User
from flask import Blueprint, render_template, request, flash
from src.core.models.Role import Role
from src.web.controllers.auth import login_required, permission_required

bp = Blueprint("users", __name__, url_prefix="/usuarios")


def parse_args(args):
    search_args = {}
    if args.get("email"):
        search_args["email"] = args.get("email")
    if args.get("activo"):
        if args.get("activo") == "True":
            search_args["activo"] = True
        elif args.get("activo") == "False":
            search_args["activo"] = False
    if args.get("rol"):
        search_args["rol"] = Role.get(nombre=args.get("rol")).id
    return search_args


@bp.get("/")
@permission_required("user_index")
def index():
    order_by = request.args.get("order_by", "id")
    order = request.args.get("order", "asc")
    page = max(int(request.args.get("page", 1)), 1)

    search_args = parse_args(request.args)

    list = User.listar_todos(
        paginate=True, order_by=order_by, order=order, page=page, **search_args
    )
    return render_template(
        "users/index.html", list=list, current_sort=order_by, current_order=order
    )


@bp.route("/new", methods=["GET", "POST"])
@permission_required("user_create")
def create():
    if request.method == "POST":
        data = _validate_site_form(request.form)
        if User.existe(email=data.get("email")):
            error = "El email ya está en uso"
            return render_template(
                "users/form.html", mode="create", error=error, user=data
            )
        User.crear(**data)
        flash("Usuario creado", "success")
        return render_template(
            "users/index.html", list=User.listar_todos(paginate=True)
        )
    return render_template("users/form.html", mode="create")


@bp.route("/<int:user_id>/edit", methods=["GET", "POST"])
@permission_required("user_update")
def edit(user_id):
    user = User.get(id=user_id)
    if request.method == "POST":
        data = _validate_site_edit_form(request.form)
        user.update(**data)
        flash("Usuario editado", "success")
        return render_template(
            "users/index.html", list=User.listar_todos(paginate=True)
        )

    user.password = ""
    return render_template("users/form.html", mode="edit", user=user)


@bp.post("/<int:user_id>/toggle_activo")
@permission_required("user_update")
def toggle_activo(user_id):
    user = User.get(id=user_id)
    if not user:
        return {"error": "Usuario no encontrado"}, 404
    user.update(activo=not user.activo)

    order_by = request.args.get("order_by", "id")
    order = request.args.get("order", "asc")
    page = max(int(request.args.get("page", 1)), 1)

    search_args = parse_args(request.args)

    list = User.listar_todos(
        paginate=True, order_by=order_by, order=order, page=page, **search_args
    )
    return render_template(
        "users/index.html", list=list, current_sort=order_by, current_order=order
    )


@bp.post("/<int:user_id>/delete")
@permission_required("user_destroy")
def delete(user_id):
    user = User.get(id=user_id)
    if not user:
        return {"error": "Usuario no encontrado"}, 404
    user.borrado_logico()
    flash("Usuario eliminado", "warning")

    order_by = request.args.get("order_by", "id")
    order = request.args.get("order", "asc")
    page = max(int(request.args.get("page", 1)), 1)

    search_args = parse_args(request.args)

    list = User.listar_todos(
        paginate=True, order_by=order_by, order=order, page=page, **search_args
    )
    return render_template(
        "users/index.html", list=list, current_sort=order_by, current_order=order
    )
