# src/web/controllers/historic_sites.py
from flask import (
    Blueprint,
    request,
    render_template,
    redirect,
    url_for,
    flash,
    abort,
    Response,
    session,
)
from src.core.db import db
from src.core.models.SitioHistorico import HistoricSite
from src.web.utils.sites import _validate_site_form
from src.web.controllers.auth import permission_required
from src.core.models.Tag import Tag
import csv
import io
from datetime import datetime
from flask import current_app
from src.web.utils import uploader
from src.core.models.ImagenesSitioHistorico import ImagenesSitioHistorico
from src.web.utils.minio_urls import get_presigned_url


bp = Blueprint("sites", __name__, url_prefix="/sitios")

# ---------- Rutas ----------


@bp.route("/", methods=["GET"])
@permission_required("site_index")
def index():
    page = max(int(request.args.get("page", 1)), 1)
    per_page = 25
    pagination = HistoricSite.buscar_paginado(request.args, page, per_page)

    # mini URL de portada para cada sitio
    for s in pagination.items:
        # 1) si ya tenés sincronizado HistoricSite.imagen con la portada:
        if s.imagen:
            s.portada_url = get_presigned_url(s.imagen)
        else:
            s.portada_url = None

    # etiquetas ordenadas
    etiquetas_lista = Tag.listar_todos(order_by="nombre", order="asc")

    return render_template(
        "sites/index.html",
        pagination=pagination,
        items=pagination.items,
        etiquetas_lista=etiquetas_lista,
    )


@bp.route("/new", methods=["GET", "POST"])
@permission_required("site_create")
def create():
    if request.method == "POST":
        data = _validate_site_form(request.form)

        site = HistoricSite.crear(
            **data,
            user_id=session.get("user_id"),
            etiquetas=Tag.map_id(ids=request.form.getlist("etiquetas")),
        )

        # --- GALERÍA: múltiples imágenes con metadata ---
        galeria_files = request.files.getlist("galeria_archivo")
        titulos = request.form.getlist("galeria_titulo")
        descripciones = request.form.getlist("galeria_descripcion")
        ordenes = request.form.getlist("galeria_orden")
        portada_index = request.form.get(
            "galeria_portada"
        )  # puede ser "0", "1", etc. o None

        # contar solo las imágenes que realmente tienen archivo
        nuevos_con_archivo = sum(1 for f in galeria_files if f and f.filename)

        if len(site.imagenes) + nuevos_con_archivo > 10:
            raise ValueError("Máximo 10 imágenes por sitio")

        portada_img = None
        if nuevos_con_archivo > 0:
            portada_img = ImagenesSitioHistorico.crear_multiples(
                sitio_id=site.id,
                files=galeria_files,
                titulos=titulos,
                descripciones=descripciones,
                ordenes=ordenes,
                portada_index=portada_index,
            )

        # si hay portada entre las imágenes, sincronizamos con campo HistoricSite.imagen
        if portada_img:
            site.imagen = portada_img.image_path

        db.session.commit()

        flash("Sitio creado", "success")
        return redirect(url_for("sites.index"))
    return render_template("sites/form.html", mode="create")


@bp.route("/<int:site_id>/edit", methods=["GET", "POST"])
@permission_required("site_update")
def edit(site_id):
    site = HistoricSite.get(id=site_id) or abort(404)

    if request.method == "POST":
        data = _validate_site_form(request.form)

        # actualizar campos básicos del sitio + etiquetas
        site = site.update(
            **data,
            user_id=session.get("user_id"),
            etiquetas=Tag.map_id(ids=request.form.getlist("etiquetas")),
        )

        # ---------- GALERÍA: EXISTENTES ----------
        ids_exist = request.form.getlist("galeria_existente_id")
        titulos_exist = request.form.getlist("galeria_existente_titulo")
        descs_exist = request.form.getlist("galeria_existente_descripcion")
        ordenes_exist = request.form.getlist("galeria_existente_orden")
        borrar_ids = request.form.getlist("galeria_eliminar")  # checkboxes value=ID

        # --- CONTROL DE PORTADA vs ELIMINACIÓN ---
        borrar_ids_set = {x for x in borrar_ids if x}

        portada = request.form.get("galeria_portada")

        if not portada:
            flash("Debés seleccionar una imagen como portada.", "danger")
            return render_template(
                "sites/form.html",
                mode="edit",
                site=site,
            )

        portada_actual = next((img for img in site.imagenes if img.es_portada), None)

        # Regla 1: no podés setear como portada una imagen que también marcás para borrar
        if portada and portada in borrar_ids_set:
            flash(
                "La imagen seleccionada como portada también está marcada para eliminarse. Corregí la selección.",
                "danger",
            )
            return render_template(
                "sites/form.html",
                mode="edit",
                site=site,
            )

        # Regla 2: no podés eliminar la portada actual si no dejás otra portada válida
        if portada_actual and str(portada_actual.id) in borrar_ids_set and not portada:
            # si NO hay nueva portada, o la 'nueva portada' también está en borrar_ids -> bloqueamos
            flash(
                "No podés eliminar la portada actual sin elegir otra imagen como portada.",
                "danger",
            )
            return render_template(
                "sites/form.html",
                mode="edit",
                site=site,
            )

        ImagenesSitioHistorico.actualizar_existentes(
            sitio_id=site.id,
            ids=ids_exist,
            titulos=titulos_exist,
            descripciones=descs_exist,
            ordenes=ordenes_exist,
            borrar_ids=borrar_ids,
        )

        # ---------- GALERÍA: NUEVAS ----------
        galeria_files = request.files.getlist("galeria_archivo")
        titulos_new = request.form.getlist("galeria_titulo")
        descs_new = request.form.getlist("galeria_descripcion")
        ordenes_new = request.form.getlist("galeria_orden")

        actuales = len(site.imagenes)
        eliminadas = len([x for x in borrar_ids if x])
        nuevos_con_archivo = sum(1 for f in galeria_files if f and f.filename)

        if actuales - eliminadas + nuevos_con_archivo > 10:
            raise ValueError("Máximo 10 imágenes por sitio")

        nuevas_imgs = ImagenesSitioHistorico.crear_multiples_edit(
            sitio_id=site.id,
            files=galeria_files,
            titulos=titulos_new,
            descripciones=descs_new,
            ordenes=ordenes_new,
        )

        db.session.flush()  # para que nuevas imágenes tengan id

        # ---------- PORTADA ----------

        nueva_portada_id = None

        if portada:
            # Caso 1: portada es una imagen existente (ID en ids_exist)
            if portada in ids_exist:
                try:
                    nueva_portada_id = int(portada)
                except ValueError:
                    nueva_portada_id = None

            # Caso 2: portada es una imagen nueva, ej. "new-0"
            elif portada.startswith("new-"):
                try:
                    idx = int(portada.split("-", 1)[1])
                    if 0 <= idx < len(nuevas_imgs):
                        nueva_portada_id = nuevas_imgs[idx].id
                except (ValueError, IndexError):
                    nueva_portada_id = None

        portada_img_new = None
        if nueva_portada_id is not None:
            portada_img_new = ImagenesSitioHistorico.actualizar_portada(
                sitio_id=site.id, nueva_portada_id=nueva_portada_id
            )
        ImagenesSitioHistorico.actualizar_portada(
            sitio_id=site.id, nueva_portada_id=portada
        )

        if portada_img_new:
            # Si se eligió una nueva imagen como portada, esa manda
            site.imagen = portada_img_new.image_path

        db.session.commit()

        flash("Sitio actualizado", "success")
        return redirect(url_for("sites.index"))

    # GET
    return render_template("sites/form.html", mode="edit", site=site)


@bp.route("/<int:site_id>/delete", methods=["POST"])
@permission_required("site_destroy")
def delete(site_id):
    site = HistoricSite.get(id=site_id) or abort(404)
    site.borrado_logico(user_id=session.get("user_id"))
    flash("Sitio eliminado", "warning")
    return redirect(url_for("sites.index"))


@bp.route("/<int:site_id>/historial", methods=["GET"])
@permission_required("site_view_history")
def historial(site_id):
    site = HistoricSite.get(id=site_id) or abort(404)
    historial = site.get_historial(**request.args)
    return render_template("sites/historial.html", historial=historial, sitio=site)


@bp.route("/exportar", methods=["GET"])
@permission_required("site_export")
def export_csv():
    # --- chequeo de permisos ---
    if session.get("rol_name") != "admin" and not session.get("es_super_admin"):
        flash("No tenés permisos para exportar", "danger")
        return redirect(url_for("sites.index"))

    # --- armar query con filtros ---
    sitios = HistoricSite.buscar_filtrado(request.args).all()

    if not sitios:
        flash("No hay datos para exportar", "warning")
        return redirect(url_for("sites.index"))

    # --- generar CSV en memoria ---
    output = io.StringIO()
    writer = csv.writer(output)

    # encabezados
    writer.writerow(
        [
            "ID",
            "Nombre",
            "Descripción breve",
            "Ciudad",
            "Provincia",
            "Estado de conservación",
            "Fecha de registro",
            "Latitud",
            "Longitud",
            "Tags",
        ]
    )

    for sitio in sitios:
        # Evita errores si algún campo está vacío
        fecha_registro = (
            sitio.creado.strftime("%Y-%m-%d %H:%M")
            if getattr(sitio, "creado", None)
            else ""
        )

        # Si hay tags, los exporta ordenados alfabéticamente y separados por "; "
        tags = ""
        if hasattr(sitio, "etiquetas") and sitio.etiquetas:
            tags = "; ".join(sorted([t.nombre for t in sitio.etiquetas]))

        writer.writerow(
            [
                sitio.id or "",
                sitio.nombre or "",
                sitio.descripcion_breve or "",
                sitio.ciudad or "",
                sitio.provincia or "",
                sitio.estado_conservacion or "",
                fecha_registro,
                sitio.latitud or "",
                sitio.longitud or "",
                tags,
            ]
        )

    # nombre de archivo dinámico
    filename = f"sitios_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"

    # respuesta HTTP con attachment
    response = Response(output.getvalue(), mimetype="text/csv")
    response.headers["Content-Disposition"] = f"attachment; filename={filename}"
    return response
