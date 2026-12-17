from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.core.models.Tag import Tag, slugify_unicode
from src.web.controllers.auth import login_required, permission_required

bp = Blueprint("tags", __name__, url_prefix="/tags")


# --- Listar tags ---
@bp.route("/")
@permission_required("tag_index")
def index():
    q = request.args.get("q", "")
    order = request.args.get("order", "nombre")
    page = request.args.get("page", 1, type=int)

    tags = Tag.buscar(q=q, order=order, page=page, per_page=25)
    return render_template("tags/index.html", tags=tags, q=q, order=order)


# --- Crear tag ---
@bp.route("/create", methods=["GET", "POST"])
@login_required
@permission_required("tag_new")
def create():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        try:
            Tag.crear(nombre)
            flash("Tag creado con éxito", "success")
            return redirect(url_for("tags.index"))
        except Exception as e:
            flash(str(e), "danger")
    return render_template("tags/form.html")


# --- Editar tag ---
@bp.route("/<int:id>/edit", methods=["GET", "POST"])
@login_required
@permission_required("tag_update")
def edit(id):
    tag = Tag.get_by_id(id)
    if request.method == "POST":
        nuevo_nombre = request.form.get("nombre")
        try:
            tag.nombre = nuevo_nombre
            tag.slug = slugify_unicode(nuevo_nombre)
            tag.save()
            flash("Tag editado correctamente", "success")
            return redirect(url_for("tags.index"))
        except Exception as e:
            flash(str(e), "danger")
    return render_template("tags/form.html", tag=tag)


# --- Eliminar tag ---
@bp.route("/<int:id>/delete", methods=["POST"])
@login_required
@permission_required("tag_destroy")
def delete(id):
    tag = Tag.get_by_id(id)
    try:
        tag.delete()
        flash("Tag eliminado", "success")
    except Exception as e:
        flash(str(e), "danger")
    return redirect(url_for("tags.index"))
