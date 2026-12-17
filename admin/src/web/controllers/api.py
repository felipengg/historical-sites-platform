from flask import Blueprint, jsonify, request
from src.core.db import db
from src.core.models.Tag import Tag
from src.core.models.SitioHistorico import HistoricSite
from src.core.models.User import User
from src.web.schemas.sites import (
    site_schema,
    sites_schema,
    site_filter_schema,
    reviews_schema,
    review_schema,
    site_form_schema,
)
from src.core.models.favorite import Favorite
from src.core.models.oauth_user import OAuthUser
from src.web.schemas.tags import tag_schema, tags_schema
from src.web.helpers.jwt_auth import jwt_required, optional_jwt
from datetime import datetime   
from src.web.schemas.oauth_user import oauth_user_schema

## Direccion general de la API
bp = Blueprint("api", __name__, url_prefix="/api")


@bp.route("/", methods=["GET"])
def index():
    sites = HistoricSite.get_site_by_location(
        "-34.9234229", "-57.9542565", "52900"
    )  # Ejemplo: buscar sitios en un radio de 5 km de Buenos Aires
    return (
        jsonify(
            {
                "message": "API de Sitios Históricos",
                "sample_sites_near_buenos_aires": sites_schema.dump(sites),
            }
        ),
        200,
    )


## SITIOS
@bp.route("/sites", methods=["GET"])
@optional_jwt
def sites_index():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 25, type=int)

    params = request.args.to_dict()
    favoritos = params.pop("favoritos", None)

    # Filtros validados
    args = site_filter_schema.load(params)
    # FILTRO DE FAVORITOS (opcional)

    if favoritos == "true":
        from src.web.helpers.jwt_auth import jwt_required
        from src.core.models.oauth_user import OAuthUser

        try:
            jwt_required(lambda: None)()  # valida token
        except:
            return jsonify({"error": "Debes iniciar sesión para ver favoritos"}), 401

        # Asegurar que existe request.current_user
        user_data = getattr(request, "current_user", None)
        if not user_data:
            return jsonify({"error": "Debes iniciar sesión para ver favoritos"}), 401

        user_id = request.current_user["user_id"]
        user = OAuthUser.get_by_id(user_id)

        # Obtener IDs de favoritos del usuario
        fav_ids = [f.site_id for f in user.favorites.all()]

        # Si no tiene favoritos → devolver vacío
        if not fav_ids:
            return jsonify({
                "data": [],
                "meta": {
                    "page": 1,
                    "per_page": per_page,
                    "total": 0,
                    "pages": 0
                }
            }), 200

        # Aplicar filtro directamente en la query base
        paginated = HistoricSite.query.filter(
            HistoricSite.id.in_(fav_ids),
            HistoricSite.deleted.is_(False)
        ).paginate(page=page, per_page=per_page, error_out=False)

        items = paginated.items

        return jsonify({
            "data": sites_schema.dump(items),
            "meta": {
                "page": paginated.page,
                "per_page": paginated.per_page,
                "total": paginated.total,
                "pages": paginated.pages,
                "favoritos": True
            }
        }), 200


    # Buscar + filtrar + paginar (lo hace el modelo)
    paginated = HistoricSite.buscar_paginado(args, page, per_page)

    # Esto es una LISTA de Python
    items = paginated.items

    order_by = request.args.get("ordenar_por")

    # ---- ORDENAMIENTO EN PYTHON ----
    if order_by == "fecha_asc":
        items = sorted(items, key=lambda s: s.creado)

    elif order_by == "fecha_desc":
        items = sorted(items, key=lambda s: s.creado, reverse=True)

    elif order_by == "nombre_asc":
        items = sorted(items, key=lambda s: s.nombre.lower())

    elif order_by == "nombre_desc":
        items = sorted(items, key=lambda s: s.nombre.lower(), reverse=True)
    elif order_by == "rating_asc":
        items = sorted(items, key=lambda s: s.get_puntuacion_media(s.id) or 0)

    elif order_by == "rating_desc":
        items = sorted(items, key=lambda s: s.get_puntuacion_media(s.id) or 0, reverse=True)

    # devolver la misma metadata de paginate
    return jsonify({
        "data": sites_schema.dump(items),
        "meta": {
            "page": paginated.page,
            "per_page": paginated.per_page,
            "total": paginated.total,
            "pages": paginated.pages
        }
    }), 200
    
## Endpoint de emergencia
@bp.route("/sitesV2", methods=["GET"])
def sites_indexV2():    
    ## order_by : creado, name, rating, visits
    ## order: asc, desc
    ## por defecto: creado, desc
    
    ## filtros: 
    # tags (monumento,infraestructura-cultural,etc) - formato slug
    # text: string que compara varios campos. probablemente usar ese para la barra
    # city
    # province
    
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 25, type=int)
    if request.args.get("order_by"):
        order_by = request.args.get("order_by")
    elif request.args.get("ordenar_por"):
        order_by = request.args.get("ordenar_por")
    else:
        order_by = "creado"
    order = request.args.get("order", "desc")
    
    try: 
        args = site_filter_schema.load(request.args)
    except Exception as err:
        return jsonify({"Validation Error": err.messages}), 400

    paginated = HistoricSite.buscar_paginado(args, page, per_page, order_by=order_by, order=order)
    items = paginated.items
    return jsonify({
        "data": sites_schema.dump(items),
        "meta": {
            "page": paginated.page,
            "per_page": paginated.per_page,
            "total": paginated.total,
            "pages": paginated.pages,
            "order_by": order_by,
            "order": order,
            ## Campo de filtros en el return, por si sirve para algo en el front
            "filters": {k: v for k, v in request.args.items() if k not in ("page", "per_page", "order_by", "order")}
        }
    }), 200

@bp.route("/sites/<int:site_id>", methods=["GET"])
def get_site(site_id):
    site = HistoricSite.get(id=site_id)
    if not site:
        return jsonify({"error": "No se encontro el sitio"}), 404
    
    site.visit_count()

    if site:
        return site_schema.dump(site)
    return jsonify({"error": "No se encontro el sitio"}), 404


@bp.route("/sites", methods=["POST"])
def post_site():
    ## Bloqueado porque los issues no lo piden, sería una falla de seguridad tener el endpoint abierto
    return (
        jsonify(
            {
                "message": "Este endpoint no está disponible en la versión actual de la API"
            }
        ),
        501,
    )

    ## Temporal hasta integrar login
    user_id = request.args.get("user_id", 1)

    ## Mapear input en ingles a lo que acepta el constructor
    mapped_args = site_form_schema.load(request.args)

    site = HistoricSite.crear(**mapped_args, user_id=user_id)
    return jsonify({"data": site_schema.dump(site)}), 201


@bp.route("/sites/visits", methods=["GET"])
def get_most_visited_sites():
    """Retorna los 5 sitios más visitados"""
    sites = HistoricSite.get_mas_visitados(limit=5)

    return jsonify({"data": sites_schema.dump(sites)}), 200


@bp.route("/sites/stars", methods=["GET"])
def get_top_rated_sites():
    """Retorna los 5 sitios mejor calificados con su puntuación media"""
    sites_with_ratings = HistoricSite.get_mejores_puntuados(limit=5)

    # Construir respuesta con sitio y puntuación
    data = []
    for site, rating in sites_with_ratings:
        site_data = site_schema.dump(site)
        site_data["puntuacion_media"] = round(rating, 2)
        data.append(site_data)

    return jsonify({"data": data}), 200


@bp.route("/sites/newest", methods=["GET"])
def get_newest_sites():
    """Retorna los 5 sitios más nuevos"""
    sites = HistoricSite.get_mas_nuevos(limit=5)

    return jsonify({"data": sites_schema.dump(sites)}), 200


## RESEÑAS
@bp.route("/sites/<int:site_id>/reviews", methods=["GET"])
def get_site_reviews(site_id):
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 25, type=int)

    site = HistoricSite.get(id=site_id)
    if not site:
        return jsonify({"error": "No se encontro el sitio"}), 404

    data = site.get_reviews(page=page, per_page=per_page)
    return (
        jsonify(
            {
                "data": reviews_schema.dump(data.items),
                "meta": {
                    "page": page,
                    "per_page": per_page,
                    "total": data.total,
                    "pages": data.pages,
                },
            }
        ),
        200,
    )


@bp.route("/sites/<int:site_id>/reviews/<int:review_id>", methods=["GET"])
def get_site_review(site_id, review_id):
    ## La estructura de llamado es rara. Se pide el id del sitio aunque no es estrictamente necesario. Pero bueh, es lo que se pide
    site = HistoricSite.get(id=site_id)
    if not site:
        return jsonify({"error": "No se encontro el sitio"}), 404

    from src.core.models.SiteReview import SiteReview

    review = SiteReview.get(id=review_id)
    if not review:
        return jsonify({"error": "No se encontro la reseña"}), 404

    return jsonify({"data": review_schema.dump(review)}), 200


@bp.route("/sites/<int:site_id>/reviews", methods=["POST"])
@jwt_required
def post_site_review(site_id):
    from src.core.models.FeatureFlags import FeatureFlag
    
    # Verificar si las reseñas están habilitadas
    reviews_flag = FeatureFlag.buscar_por(nombre="reviews_enabled")
    if reviews_flag and not reviews_flag[0].esta_activa:
        return jsonify({
            "error": "Las reseñas están temporalmente deshabilitadas"
        }), 403
    
    user_id = request.current_user["user_id"]
    user = OAuthUser.get_by_id(user_id)

    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    site = HistoricSite.get(id=site_id)
    if not site:
        return jsonify({"error": "No se encontro el sitio"}), 404
    
    from src.core.models.SiteReview import SiteReview
    if not SiteReview.can_review(site_id=site_id, oauth_user_id=user.id)["result"]:
        return jsonify({"error": SiteReview.can_review(site_id=site_id, oauth_user_id=user.id)["reason"]}), 400

    # Obtener datos del body JSON
    data = request.get_json()
    rating = data.get("rating", None)
    comment = data.get("comment", None)

    if not rating or not comment:
        return (
            jsonify(
                {"error": "Faltan datos, el rating y el comentario son obligatorios"}
            ),
            400,
        )
    
    if rating < 1 or rating > 5:
        return (
            jsonify({"error": "El rating debe estar entre 1 y 5"}),
            400,
        )
    
    if len(comment.strip()) < 20 or len(comment) > 1000:
        return (
            jsonify({"error": "El comentario debe tener entre 20 y 1000 caracteres"}),
            400,
        )

    # Crear review usando el método del modelo
    review = user.create_review(site_id, rating, comment)

    return (
        jsonify(
            {
                "message": "Reseña creada exitosamente",
                "data": review_schema.dump(review),
            }
        ),
        201,
    )

@bp.route("/sites/<int:site_id>/reviews/<int:review_id>", methods=["PUT"])
@jwt_required
def update_site_review(site_id, review_id):
    user_id = request.current_user["user_id"]
    user = OAuthUser.get_by_id(user_id)

    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    site = HistoricSite.get(id=site_id)
    if not site:
        return jsonify({"error": "No se encontro el sitio"}), 404

    from src.core.models.SiteReview import SiteReview

    review = SiteReview.get(id=review_id)
    if not review:
        return jsonify({"error": "No se encontro la reseña"}), 404
    
    if review.oauth_user_id != user.id:
        return jsonify({"error": "No tienes permiso para editar esta reseña"}), 403

    # Obtener datos del body JSON
    data = request.get_json()
    rating = data.get("rating", None)
    comment = data.get("comment", None)

    if not rating or not comment:
        return (
            jsonify(
                {"error": "Faltan datos, el rating y el comentario son obligatorios"}
            ),
            400,
        )
    
    if rating < 1 or rating > 5:
        return (
            jsonify({"error": "El rating debe estar entre 1 y 5"}),
            400,
        )
    
    if len(comment.strip()) < 20 or len(comment) > 1000:
        return (
            jsonify({"error": "El comentario debe tener entre 20 y 1000 caracteres"}),
            400,
        )

    review.update(rating=rating, comment=comment)

    return (
        jsonify(
            {
                "message": "Reseña actualizada exitosamente",
                "data": review_schema.dump(review),
            }
        ),
        200,
    )


@bp.route("/sites/<int:site_id>/reviews/<int:review_id>", methods=["DELETE"])
def delete_site_review(site_id, review_id):
    site = HistoricSite.get(id=site_id)
    if not site:
        return jsonify({"error": "No se encontro el sitio"}), 404

    from src.core.models.SiteReview import SiteReview

    review = SiteReview.get(id=review_id)
    if not review:
        return jsonify({"error": "No se encontro la reseña"}), 404

    review.borrado_fisico()
    return jsonify({}), 200

@bp.route("/sites/<int:site_id>/reviews/me", methods=["GET"])
@jwt_required
def can_I_review(site_id):
    user_id = request.current_user["user_id"]
    user = OAuthUser.get_by_id(user_id)

    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    site = HistoricSite.get(id=site_id)
    if not site:
        return jsonify({"error": "No se encontro el sitio"}), 404
    
    from src.core.models.SiteReview import SiteReview

    ## True si no hay ninguna reseña pendiente o aprobada
    res = SiteReview.can_review(site_id=site_id, oauth_user_id=user.id)
    return jsonify({"response": res}), 200

@bp.route("/me/reviews", methods=["GET"])
@jwt_required
def get_my_reviews():
    """
    Devuelve las reseñas hechas por el usuario autenticado,
    con paginación y orden por fecha (asc/desc).
    """
    from src.core.models.SiteReview import SiteReview

    user_id = request.current_user["user_id"]

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 25, type=int)
    order = request.args.get("order", "desc")

    query = SiteReview.query.filter_by(
        oauth_user_id=user_id,
    )

    # Orden por fecha de creación
    if order == "asc":
        query = query.order_by(SiteReview.created_at.asc())
    else:
        query = query.order_by(SiteReview.created_at.desc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    items = []
    for r in pagination.items:
        items.append({
            "id": r.id,
            "site_id": r.site.id,
            "site_name": r.site.nombre,
            "rating": r.rating,
            "date": r.created_at.isoformat(),
            "comment": r.comment,
            "excerpt": (r.comment[:150] + "...") if len(r.comment) > 150 else r.comment,
            "status": r.estado,                
            "rejection_reason": r.motivo_rechazo,  
        })

    print(items)
    
    return jsonify({
        "items": items,
        "page": pagination.page,
        "pages": pagination.pages,
        "total": pagination.total,
        "order": order,
    }), 200

# FAVORITOS
@bp.route("/sites/<int:site_id>/favorite", methods=["POST"])
@jwt_required
def favorite_site(site_id):
    user_id = request.current_user["user_id"]
    user = OAuthUser.get_by_id(user_id)

    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    site = HistoricSite.get(id=site_id)
    if not site:
        return jsonify({"error": "No se encontro el sitio"}), 404

    # Usar método del modelo
    user.add_favorite(site_id)

    return jsonify({"message": "Sitio agregado a favoritos"}), 201


@bp.route("/sites/<int:site_id>/favorite", methods=["DELETE"])
@jwt_required
def unfavorite_site(site_id):
    user_id = request.current_user["user_id"]
    user = OAuthUser.get_by_id(user_id)

    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    # Usar método del modelo
    success = user.remove_favorite(site_id)

    if not success:
        return jsonify({"error": "El sitio no está en favoritos"}), 404

    return jsonify({"message": "Sitio removido de favoritos"}), 200


@bp.route("/auth/me", methods=["GET"])
@jwt_required
def get_session():
    user_id = request.current_user["user_id"]
    user = OAuthUser.get_by_id(user_id)

    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    return jsonify({"data": oauth_user_schema.dump(user)}), 200

@bp.route("/me/favorites", methods=["GET"])
@jwt_required
def get_favorites():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 5, type=int)
    order = request.args.get("order", "desc")

    user_id = request.current_user["user_id"]
    user = OAuthUser.get_by_id(user_id)

    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    # Usar método del modelo
    favorites_pagination = user.get_favorites(page=page, per_page=per_page, order=order)
    sites = [fav.site for fav in favorites_pagination.items]

    return (
        jsonify(
            {
                "data": sites_schema.dump(sites),
                "meta": {
                    "page": favorites_pagination.page,
                    "per_page": favorites_pagination.per_page,
                    "total": favorites_pagination.total,
                    "pages": favorites_pagination.pages,
                    "order": order,
                },
            }
        ),
        200,
    )


@bp.route("/sites/<int:site_id>/is-favorite", methods=["GET"])
@jwt_required
def is_favorite(site_id):
    user_id = request.current_user["user_id"]
    user = OAuthUser.get_by_id(user_id)

    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    # Usar método del modelo
    is_fav = user.is_favorite(site_id)

    return jsonify({"is_favorite": is_fav}), 200


# TAGS
@bp.route("/tags", methods=["GET"])
def tag_index():
    return tags_schema.dump(Tag.listar_todos())


# PROVINCIAS
@bp.route("/provincias", methods=["GET"])
def provincias_index():
    # Obtener provincias distintas
    provincias = (
        db.session.query(HistoricSite.provincia)
        .filter(HistoricSite.deleted.is_(False))
        .distinct()
        .order_by(HistoricSite.provincia.asc())
        .all()
    )

    # provincias ahora es una lista de tuplas → [(provincia,), (provincia,)...]
    provincias = [p[0] for p in provincias if p[0]]

    return jsonify({"data": provincias}), 200


# FEATURE FLAGS - Endpoints públicos
@bp.route("/feature-flags/portal-maintenance", methods=["GET"])
def get_portal_maintenance_status():
    """
    Verifica si el portal está en modo mantenimiento.
    Endpoint público (sin autenticación).
    """
    from src.core.models.FeatureFlags import FeatureFlag
    
    flag_list = FeatureFlag.buscar_por(nombre="portal_maintenance_mode")
    flag = flag_list[0] if flag_list else None
    
    if not flag:
        return jsonify({
            "enabled": False,
            "message": ""
        }), 200
    
    return jsonify({
        "enabled": flag.esta_activa,
        "message": flag.mensaje_mantenimiento or "El portal está en mantenimiento. Vuelve pronto."
    }), 200


@bp.route("/feature-flags/reviews-enabled", methods=["GET"])
def get_reviews_enabled_status():
    """
    Verifica si las reseñas están habilitadas.
    Endpoint público (sin autenticación).
    """
    from src.core.models.FeatureFlags import FeatureFlag
    
    flag_list = FeatureFlag.buscar_por(nombre="reviews_enabled")
    flag = flag_list[0] if flag_list else None
    
    if not flag:
        return jsonify({
            "enabled": True,  # Por defecto habilitado
            "message": ""
        }), 200
    
    return jsonify({
        "enabled": flag.esta_activa,
        "message": flag.mensaje_mantenimiento or "Las reseñas están temporalmente deshabilitadas."
    }), 200
