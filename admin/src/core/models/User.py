from src.web import db
from src.core.models.Base import BaseModel
from src.core.models.Role import Role
from src.core.models.SitioHistorico import HistoricSite
import bcrypt

favorites = db.Table(
    "favoritos",
    db.Column("user_id", db.Integer, db.ForeignKey("users.id"), primary_key=True),
    db.Column(
        "sitio_id", db.Integer, db.ForeignKey("historic_sites.id"), primary_key=True
    ),
)


class User(BaseModel):
    """
    Modelo que representa un usuario del sistema.

    Cada usuario tiene un rol asociado que determina sus permisos y puede ser
    administrador, superadministrador o usuario común. Incluye manejo de contraseñas
    seguras mediante hashing con bcrypt, control de estado (activo/baneado) y
    borrado lógico.
    """

    __tablename__ = "users"
    __filter_blacklist__ = ["password"]
    __paginates__ = True

    email = db.Column(db.String, nullable=False, index=True)
    nombre = db.Column(db.String, nullable=False)
    apellido = db.Column(db.String, nullable=False)
    password = db.Column(db.String, nullable=False)
    rol = db.Column(db.Integer, db.ForeignKey("roles.id"), nullable=False)
    es_super_admin = db.Column(db.Boolean, default=False, nullable=False)

    rol_relacion = db.relationship("Role", backref=db.backref("users", lazy=True))

    ## Para baneo, reversible
    activo = db.Column(db.Boolean, default=True)
    ## Para borrado logico, irreversible; no se evalúa email de usuarios borrados
    deleted = db.Column(db.Boolean, default=False)

    favoritos = db.relationship(
        "HistoricSite", secondary="favoritos", backref="favorited_by", lazy="dynamic"
    )

    @classmethod
    def crear(cls, **kwargs) -> object:
        """
        Crea un nuevo usuario aplicando hash a la contraseña y estableciendo su rol.

        Args:
            **kwargs: Atributos del usuario, incluyendo 'password' y 'rol' (como objeto o string).

        Returns:
            object: Instancia creada de `User`.
        """
        if "password" in kwargs:
            kwargs["password"] = cls().hash_password(kwargs["password"])
        if "rol" in kwargs and kwargs["rol"] == Role.get(nombre="admin"):
            kwargs["activo"] = True

        if isinstance(kwargs["rol"], str):
            rol_string = kwargs.pop("rol")
            kwargs["rol"] = Role.get(nombre=rol_string).id

        return super().crear(**kwargs)

    def update(self, **kwargs) -> None:
        """
        Actualiza los datos del usuario, gestionando el rol y la contraseña.

        Si se incluye una nueva contraseña, se vuelve a encriptar.
        Si el rol es 'admin', el usuario se marca como activo automáticamente.

        Args:
            **kwargs: Campos a actualizar.
        """
        if "rol" in kwargs and isinstance(kwargs["rol"], str):
            rol_string = kwargs.pop("rol")
            kwargs["rol"] = Role.get(nombre=rol_string).id

        if "password" in kwargs and kwargs["password"] != "":
            kwargs["password"] = self.hash_password(kwargs["password"])
        else:
            kwargs["password"] = self.password

        if "rol" in kwargs and kwargs["rol"] == Role.get(nombre="admin"):
            kwargs["activo"] = True

        super().update(**kwargs)

    ## Encriptado y desencriptado de contraseñas. Por ahi haya que ponerlo en un modulo aparte para el tema de sesiones
    def hash_password(self, password: str) -> str:
        """
        Genera un hash seguro para la contraseña dada.

        Args:
            password (str): Contraseña en texto plano.

        Returns:
            str: Hash de la contraseña en formato UTF-8.
        """
        salt = bcrypt.gensalt(rounds=10)
        return bcrypt.hashpw(password.encode(), salt).decode("utf-8")

    def check_password(self, password: str) -> bool:
        """
        Verifica si la contraseña proporcionada coincide con el hash almacenado.

        Args:
            password (str): Contraseña en texto plano.

        Returns:
            bool: True si la contraseña es correcta, False en caso contrario.
        """
        return bcrypt.checkpw(password.encode(), self.password.encode())

    def getPermissions(self):
        """
        Obtiene la lista de permisos asociados al usuario.

        Combina los permisos derivados de su rol con la condición
        de superadministrador si aplica.

        Returns:
            list[str]: Lista de nombres de permisos del usuario.
        """
        perms = self.rol_relacion.getPermissions(self.es_super_admin)
        return perms

    def add_favorite(self, sitio):
        """
        Agrega un sitio favorito al usuario.

        Args:
            sitio (int): ID del sitio a agregar como favorito.
        """
        if sitio in self.favoritos:
            return "El sitio ya se encuentra en favoritos"
        self.favoritos.append(sitio)
        db.session.commit()
        return "Sitio agregado a favoritos"

    def remove_favorite(self, sitio):
        """
        Elimina un sitio favorito del usuario.

        Args:
            sitio (int): ID del sitio a eliminar como favorito.
        """
        if sitio not in self.favoritos:
            return "El sitio no se encuentra en favoritos"
        self.favoritos.remove(sitio)
        db.session.commit()
        return "Sitio eliminado de favoritos"

    def get_favorites(self, page=1, per_page=25):
        """
        Obtiene los sitios favoritos del usuario.

        Returns:
            list[int]: Lista de sitios favoritos paginada.
        """
        return self.favoritos.paginate(page=page, per_page=per_page, error_out=False)

    def __repr__(self):
        """
        Retorna una representación legible del usuario, útil para depuración.

        Returns:
            str: Representación con email, nombre, apellido, rol y estado.
        """
        return f"<User {self.email, self.nombre, self.apellido, self.rol, self.activo}>"
