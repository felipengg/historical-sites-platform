from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    jsonify,
    session,
)
from src.core.models.SiteReview import SiteReview
from src.core.models.SitioHistorico import HistoricSite
from src.core.models.oauth_user import OAuthUser
from src.core.db import db
from src.web.schemas.reviews import (
    ReviewFilterSchema,
    ReviewSchema,
    ReviewModerateSchema,
    ReviewDetailSchema,
)
from src.web.controllers.auth import login_required, permission_required
from datetime import datetime
from marshmallow import ValidationError

bp = Blueprint("reviews", __name__, url_prefix="/reviews")


@bp.get("/")
@login_required
@permission_required("review_index")
def index():
    """Listado de reseñas con filtros"""

    # Limpiar parámetros vacíos del request
    filters_raw = {k: v for k, v in request.args.items() if v and v.strip()}

    # Obtener parámetros de filtro
    schema = ReviewFilterSchema()
    try:
        filters = schema.load(filters_raw)
    except ValidationError as err:
        flash(f"Error en los filtros: {err.messages}", "danger")
        filters = {"page": 1, "per_page": 25, "sort_by": "fecha_desc"}

    # Construir query
    query = SiteReview.query

    # Aplicar filtros
    if filters.get("estado"):
        query = query.filter(SiteReview.estado == filters["estado"])

    if filters.get("site_id"):
        query = query.filter(SiteReview.site_id == filters["site_id"])

    if filters.get("rating_min"):
        query = query.filter(SiteReview.rating >= filters["rating_min"])

    if filters.get("rating_max"):
        query = query.filter(SiteReview.rating <= filters["rating_max"])

    if filters.get("fecha_desde"):
        query = query.filter(SiteReview.creado >= filters["fecha_desde"])

    if filters.get("fecha_hasta"):
        # Agregar un día para incluir todo el día
        from datetime import timedelta

        fecha_hasta = datetime.combine(filters["fecha_hasta"], datetime.max.time())
        query = query.filter(SiteReview.creado <= fecha_hasta)

    if filters.get("usuario_email"):
        # Buscar por email en oauth_users
        usuarios = OAuthUser.query.filter(
            OAuthUser.email.ilike(f"%{filters['usuario_email']}%")
        ).all()
        if usuarios:
            user_ids = [u.id for u in usuarios]
            query = query.filter(SiteReview.oauth_user_id.in_(user_ids))
        else:
            # No hay usuarios con ese email, no retornar resultados
            query = query.filter(SiteReview.id == -1)

    # Aplicar orden
    sort_by = filters.get("sort_by", "fecha_desc")
    if sort_by == "fecha_asc":
        query = query.order_by(SiteReview.creado.asc())
    elif sort_by == "fecha_desc":
        query = query.order_by(SiteReview.creado.desc())
    elif sort_by == "rating_asc":
        query = query.order_by(SiteReview.rating.asc())
    elif sort_by == "rating_desc":
        query = query.order_by(SiteReview.rating.desc())

    # Paginación
    page = filters.get("page", 1)
    per_page = filters.get("per_page", 25)
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    # Obtener lista de sitios para el selector
    sites = HistoricSite.query.order_by(HistoricSite.nombre).all()

    return render_template(
        "reviews/index.html",
        reviews=pagination.items,
        pagination=pagination,
        filters=filters,
        sites=sites,
    )


@bp.get("/<int:id>")
@login_required
@permission_required("review_show")
def show(id):
    """Detalle de una reseña"""
    review = SiteReview.query.get_or_404(id)
    schema = ReviewDetailSchema()
    review_data = schema.dump(review)

    return render_template(
        "reviews/detail.html", review=review, review_data=review_data
    )


@bp.post("/<int:id>/approve")
@login_required
@permission_required("review_update")
def approve(id):
    """Aprobar una reseña"""
    review = SiteReview.query.get_or_404(id)

    if review.estado == "Aprobada":
        flash("La reseña ya está aprobada", "info")
        return redirect(url_for("reviews.index"))

    try:
        user_id = session.get("user_id")
        review.aprobar(user_id)
        flash(f"Reseña aprobada exitosamente", "success")
    except Exception as e:
        flash(f"Error al aprobar la reseña: {str(e)}", "danger")

    return redirect(url_for("reviews.show", id=id))


@bp.post("/<int:id>/reject")
@login_required
@permission_required("review_update")
def reject(id):
    """Rechazar una reseña"""
    review = SiteReview.query.get_or_404(id)

    if review.estado == "Rechazada":
        flash("La reseña ya está rechazada", "info")
        return redirect(url_for("reviews.index"))

    # Validar motivo
    schema = ReviewModerateSchema()
    try:
        data = schema.load(request.form)
        motivo = data.get("motivo")

        if not motivo or len(motivo.strip()) == 0:
            flash("El motivo de rechazo es obligatorio", "danger")
            return redirect(url_for("reviews.show", id=id))

        user_id = session.get("user_id")
        review.rechazar(user_id, motivo)
        flash(f"Reseña rechazada exitosamente", "success")
    except ValidationError as err:
        flash(f"Error de validación: {err.messages}", "danger")
        return redirect(url_for("reviews.show", id=id))
    except ValueError as e:
        flash(str(e), "danger")
        return redirect(url_for("reviews.show", id=id))
    except Exception as e:
        flash(f"Error al rechazar la reseña: {str(e)}", "danger")
        return redirect(url_for("reviews.show", id=id))

    return redirect(url_for("reviews.show", id=id))


@bp.post("/<int:id>/delete")
@login_required
@permission_required("review_destroy")
def delete(id):
    """Eliminar una reseña (acción definitiva)"""
    review = SiteReview.query.get_or_404(id)

    try:
        db.session.delete(review)
        db.session.commit()
        flash("Reseña eliminada exitosamente", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error al eliminar la reseña: {str(e)}", "danger")
        return redirect(url_for("reviews.show", id=id))

    return redirect(url_for("reviews.index"))
