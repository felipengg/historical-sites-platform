from os import environ
import os
from flask import current_app
from flask_sqlalchemy import SQLAlchemy
from concurrent.futures import ThreadPoolExecutor
import random
from geoalchemy2.elements import WKTElement

db = SQLAlchemy()


## Por ahi tengamos que llamarla init_app por temas de compatibilidad con frameworks.
## Tener en cuenta por si hay un problema mas adelante
def initialize_db(app, env):
    from src.core.models.User import User

    db.init_app(app)

    with app.app_context():
        if env == "development":
            if (
                environ.get("AUTO_RESET_DB") == "True"
                or environ.get("AUTO_RESET_DB") is None
            ):
                reset_db()
                load_data()
                seed(app)
            pass

        elif env == "production":
            reset_db()
            load_data()
            seed(app)
            pass


def reset_db():
    ## IMPORTANTE: Importar todos los modelos para que se registren en SQLAlchemy
    ## Si no se hace esto, no se crean ni eliminan las tablas
    from src.core.models.Base import BaseModel
    from src.core.models.User import User
    from src.core.models.SitioHistorico import HistoricSite
    from src.core.models.HistorialSitio import SiteHistory
    from src.core.models.Role import Role, Permission, RolePermission
    from src.core.models.FeatureFlags import FeatureFlag
    from src.core.models.Tag import Tag
    from src.core.models.SiteReview import SiteReview
    from src.core.models.ImagenesSitioHistorico import ImagenesSitioHistorico
    from src.core.models.oauth_user import OAuthUser
    from src.core.models.favorite import Favorite

    engine = db.get_engine()

    # ⚠️ Borra TODO el schema, incluyendo FKs, tablas, constraints, etc.
    ## with engine.connect() as conn:
    ##    conn.execute(db.text("DROP SCHEMA public CASCADE;"))
    ##    print("Base de datos reseteada")

    db.drop_all()
    db.create_all()


def create_tables():
    from src.core.models.Base import BaseModel
    from src.core.models.User import User
    from src.core.models.SitioHistorico import HistoricSite
    from src.core.models.HistorialSitio import SiteHistory
    from src.core.models.Role import Role, Permission, RolePermission
    from src.core.models.FeatureFlags import FeatureFlag
    from src.core.models.Tag import Tag
    from src.core.models.SiteReview import SiteReview
    from src.core.models.ImagenesSitioHistorico import ImagenesSitioHistorico

    db.create_all()  # Crea las tablas si no existen para prod


## Datos de ejemplo para poblar la base
def seed(app):
    from src.core.models.Base import BaseModel

    ## Usuarios
    from src.core.models.User import User
    from src.core.models.Role import Role

    users = [
        {
            "email": f"user{i}@example.com",
            "nombre": f"User {i}",
            "apellido": f"Apellido {i}",
            "password": "12345",
            "rol": Role.get(nombre="usuario").id,
        }
        for i in range(1, 75)
    ]

    ## Multi-threading para acelerar la creación de usuarios. Es particularmente lento por el hasheo de contraseñas
    def create_user(user_data):
        with app.app_context():
            if not User.existe(email=user_data["email"]):
                user = User.crear(**user_data)
            else:
                print(f"{user_data['nombre']} ya existe")

    with ThreadPoolExecutor(max_workers=10) as executor:
        list(executor.map(create_user, users))

    from src.core.models.SitioHistorico import HistoricSite
    from src.core.models.Tag import Tag
    from src.core.models.HistorialSitio import SiteHistory

    ## Sitios Históricos
    genRandom = False
    sitios = [
        {
            "nombre": "Obelisco de Buenos Aires",
            "descripcion_breve": "Monumento histórico en la Plaza de la República.",
            "descripcion_completa": "Construido en 1936 para conmemorar el cuarto centenario de la fundación de la ciudad.",
            "ciudad": "Buenos Aires",
            "provincia": "Buenos Aires",
            "categoria": "Monumento",
            "latitud": -34.6037,
            "longitud": -58.3816,
            "location": WKTElement("POINT(-58.3816 -34.6037)", srid=4326),
            "estado_conservacion": "Bueno",
            "anio_inauguracion": 1936,
            "etiquetas": ["Arquitectura", "Monumento"],
            "visible": True,
            "tags": [],
            "imagenes_seed": [
                {
                    "file": "obelisco_1.jpg",
                    "titulo": "Obelisco de Buenos Aires",
                    "es_portada": True,
                }
            ],
        },
        {
            "nombre": "Ruinas de San Ignacio Miní",
            "descripcion_breve": "Restos de una misión jesuítica en Misiones.",
            "descripcion_completa": "Patrimonio de la Humanidad UNESCO, fundada en el siglo XVII.",
            "ciudad": "San Ignacio",
            "provincia": "Misiones",
            "categoria": "Sitio Arqueológico",
            "latitud": -27.2550,
            "longitud": -55.5350,
            "location": WKTElement("POINT(-55.5350 -27.2550)", srid=4326),
            "estado_conservacion": "Regular",
            "anio_inauguracion": 1696,
            "etiquetas": ["Sitio arqueológico", "Jesuita", "Historia"],
            "visible": True,
            "tags": [],
            "imagenes_seed": [
                {
                    "file": "ruinas_1.jpg",
                    "titulo": "Ruinas de San Ignacio Miní",
                    "es_portada": True,
                }
            ],
        },
        {
            "nombre": "Teatro Colón",
            "descripcion_breve": "Ópera icónica de la ciudad.",
            "descripcion_completa": "Considerado uno de los teatros líricos más importantes del mundo, inaugurado en 1908.",
            "ciudad": "Buenos Aires",
            "provincia": "Buenos Aires",
            "categoria": "Teatro",
            "latitud": -34.6019,
            "longitud": -58.3831,
            "location": WKTElement("POINT(-58.3831 -34.6019)", srid=4326),
            "estado_conservacion": "Bueno",
            "anio_inauguracion": 1908,
            "etiquetas": ["Arquitectura", "Infraestructura cultural"],
            "visible": True,
            "tags": [],
            "imagenes_seed": [
                {"file": "teatro_1.jpg", "titulo": "Teatro Colón", "es_portada": True}
            ],
        },
        {
            "nombre": "Teatro Colón",
            "descripcion_breve": "Ópera icónica de la ciudad.",
            "descripcion_completa": "Considerado uno de los teatros líricos más importantes del mundo, inaugurado en 1908.",
            "ciudad": "Buenos Aires",
            "provincia": "Buenos Aires",
            "categoria": "Teatro",
            "latitud": -34.6019,
            "longitud": -58.3831,
            "location": WKTElement("POINT(-58.3831 -34.6019)", srid=4326),
            "estado_conservacion": "Bueno",
            "anio_inauguracion": 1908,
            "etiquetas": ["Arquitectura", "Infraestructura cultural"],
            "visible": True,
            "tags": [],
            "imagenes_seed": [
                {"file": "teatro_1.jpg", "titulo": "Teatro Colón", "es_portada": True}
            ],
        },
        {
            "nombre": "Monumento Nacional a la Bandera",
            "descripcion_breve": "Monumento a la bandera de Argentina.",
            "descripcion_completa": "Inaugurado en 1957. Construido para conmemorar la creación de la Bandera en 1812.",
            "ciudad": "Rosario",
            "provincia": "Santa Fe",
            "categoria": "Monumento",
            "latitud": -32.9479,
            "longitud": -60.629752,
            "location": WKTElement("POINT(-60.629752 -32.9479)", srid=4326),
            "estado_conservacion": "Bueno",
            "anio_inauguracion": 1936,
            "etiquetas": ["Monumento", "Historia"],
            "visible": True,
            "tags": [],
            "imagenes_seed": [
                {"file": "monumento_1.jpg", "titulo": "Monumento Nacional a la Bandera", "es_portada": True}
            ],
        }
    ]

    if genRandom:
        for i in range(4, 51):
            new_sitio = {
                "nombre": f"Sitio Histórico {i}",
                "descripcion_breve": f"Descripción breve del sitio histórico {i}.",
                "descripcion_completa": f"Descripción completa del sitio histórico {i}, con detalles y contexto histórico.",
                "ciudad": f"Ciudad {i}",
                "provincia": f"Provincia {i}",
                "latitud": -30.0000 + i * 0.1,
                "longitud": -60.0000 + i * 0.1,
                "location": WKTElement(
                    f"POINT({-60.0000 + i * 0.1} {-30.0000 + i * 0.1})", srid=4326
                ),
                "estado_conservacion": "Bueno" if i % 2 == 0 else "Regular",
                "anio_inauguracion": 1800 + i,
                "categoria": "Museo" if i % 2 == 0 else "Monumento",
                "etiquetas": [
                    "Arquitectura",
                    "Infraestructura cultural",
                    "Sitio arqueológico",
                ],
                "visible": True,
                "tags": [],
            }
            sitios.append(new_sitio)

    from src.web.storage import storage

    minio_is_up = storage._client is not None
    if not minio_is_up:
        print("Storage not initialized. Skipping image uploads.")

    for s in sitios:
        if HistoricSite.existe(nombre=s["nombre"]):
            print(f"{s['nombre']} ya existe")
            continue

        tag_objects = []
        for t in s["etiquetas"]:
            if not Tag.existe(nombre=t):
                tag_objects.append(Tag.crear(nombre=t))
            else:
                tag_objects.append(Tag.get(nombre=t))

        s["etiquetas"] = tag_objects

        site = HistoricSite.crear(
            nombre=s["nombre"],
            descripcion_breve=s["descripcion_breve"],
            descripcion_completa=s["descripcion_completa"],
            ciudad=s["ciudad"],
            provincia=s["provincia"],
            categoria=s["categoria"],
            latitud=s["latitud"],
            longitud=s["longitud"],
            location=s["location"],
            estado_conservacion=s["estado_conservacion"],
            anio_inauguracion=s["anio_inauguracion"],
            visible=s["visible"],
            etiquetas=s["etiquetas"],
        )
        db.session.flush()

        if minio_is_up:
            BASE_DIR = os.path.dirname(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            )
            SEED_IMAGE_FOLDER = os.path.join(BASE_DIR, "seed_data", "images")

            from src.core.models.ImagenesSitioHistorico import ImagenesSitioHistorico

            image_list = s["imagenes_seed"]
            files = [
                LocalImageFile(os.path.join(SEED_IMAGE_FOLDER, i["file"]))
                for i in image_list
            ]
            titulos = [i["titulo"] for i in image_list]
            portada_index = [i["es_portada"] for i in image_list].index(True)

            try:
                portada_img = ImagenesSitioHistorico.crear_multiples(
                    sitio_id=site.id,
                    files=files,
                    descripciones=[None] * len(files),
                    ordenes=[None] * len(files),
                    titulos=titulos,
                    portada_index=portada_index,
                )
            except Exception as e:
                print(f"Seed warning: {e}. Skipping images for {site.nombre}")

            if portada_img:
                site.imagen = portada_img.image_path

        review_map = {
            1: "Un desastre",
            2: "Malardo",
            3: "Regular",
            4: "Buenardo",
            5: "Espectacular",
        }

        for i in range(1, random.randint(1, 15)):
            rating = random.randint(1, 5)

            site.add_review(rating=rating, comment=f"{review_map[rating]}")

        db.session.commit()
        portada_img = None


## Datos importantes para el normal funcionamiento de la app
## Ej: roles, permisos, cuenta de admin, etc.
def load_data():
    from src.core.models.Base import BaseModel
    from src.core.models.User import User
    from src.core.models.Role import Role, Permission, RolePermission
    from src.core.models.FeatureFlags import FeatureFlag

    ## Roles
    roles = [{"name": "admin"}, {"name": "editor"}, {"name": "usuario"}]
    id_counter = 1
    for role in roles:
        if not Role.existe(nombre=role["name"]):
            Role.crear(nombre=role["name"], id=id_counter)
        else:
            print(f"El rol {role['name']} ya existe")
        id_counter += 1

    ## Permisos
    permisos = [
        "user_index",
        "user_new",
        "user_update",
        "user_destroy",
        "user_show",
        "site_index",
        "site_new",
        "site_update",
        "site_destroy",
        "site_show",
        "site_export",
        "site_view_history",
        "tag_index",
        "tag_new",
        "tag_update",
        "tag_destroy",
        "review_index",
        "review_show",
        "review_update",
        "review_destroy",
    ]
    id_counter = 1
    for permiso in permisos:
        if not Permission.existe(nombre=permiso):
            Permission.crear(nombre=permiso, id=id_counter)
        else:
            print(f"El permiso {permiso} ya existe")
        id_counter += 1

    ## Asignar permisos a roles
    role_permissions = {
        1: permisos,  # Admin tiene todos los permisos
        2: [
            "site_index",
            "site_new",
            "site_show",
            "site_update",
            "site_view_history",
            "tag_index",
            "tag_new",
            "tag_update",
            "tag_destroy",
            "review_index",
            "review_show",
            "review_update",
            "review_destroy",
        ],  # Editor tiene permisos de moderación
        3: ["site_index"],  # Usuario no tiene permisos especiales
    }
    id_counter = 1
    for role_id, perms in role_permissions.items():
        # Corregir: obtener el primer elemento de la lista
        role_list = Role.buscar_por(id=role_id)
        if role_list:  # Si la lista no está vacía
            role = role_list[0]  # Obtener el primer (y único) elemento

            for perm_nombre in perms:
                is_last = perm_nombre == perms[-1]
                perm_list = Permission.buscar_por(nombre=perm_nombre)
                if perm_list:  # Si la lista no está vacía
                    perm = perm_list[0]  # Obtener el primer elemento

                    existing_rp = RolePermission.buscar_por(
                        id=id_counter, rol_id=role.id, permiso_id=perm.id
                    )
                    if not existing_rp:  # Si la lista está vacía
                        RolePermission.crear(
                            id=id_counter, rol_id=role.id, permiso_id=perm.id
                        )
                else:
                    print(f"El permiso {perm_nombre} no existe")
                if not is_last:
                    id_counter += 1
        else:
            print(f"El rol con id {role_id} no existe")
        id_counter += 1

    ## Tags iniciales
    from src.core.models.Tag import Tag

    tags = [
        "Monumento",
        "Museo",
        "Edificio",
        "Sitio arqueológico",
        "Infraestructura cultural",
        "Arquitectura",
        "Colonial",
        "Brutalista",
        "Postmodernismo",
        "Plaza",
    ]
    for tag in tags:
        if not Tag.existe(nombre=tag):
            Tag.crear(nombre=tag)

    ## Feature Flags
    nombres_flags = [
        "reviews_enabled",
        "portal_maintenance_mode",
        "admin_maintenance_mode",
    ]
    id_counter = 1
    for flag_name in nombres_flags:
        if not FeatureFlag.existe(nombre=flag_name):
            FeatureFlag.crear(id=id_counter, nombre=flag_name, esta_activa=False)
        else:
            print(f"La feature flag {flag_name} ya existe")
        id_counter += 1

    ## Cuenta de super admin
    admin = User.buscar_por(es_super_admin=True)
    if not admin:
        User.crear(
            nombre="Admin",
            apellido="Admin",
            password="12345",
            email="admin@ejemplo.com",
            rol=Role.get(nombre="admin").id,
            es_super_admin=True,
        )


class LocalImageFile:
    def __init__(self, path):
        self.path = path
        self.filename = os.path.basename(path)
        self.content_type = "image/jpeg"  # or detect if needed

    def read(self):
        with open(self.path, "rb") as f:
            return f.read()
