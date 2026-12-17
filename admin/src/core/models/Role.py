from src.core.db import db
from src.core.models.Base import BaseModel


class Role(BaseModel):
    """
    Modelo que representa un rol dentro del sistema.

    Cada rol define un conjunto de permisos asociados que determinan
    las acciones que un usuario puede realizar. Los roles pueden ser
    estándar o tener permisos completos si el usuario es superadministrador.
    """

    __tablename__ = "roles"

    id = db.Column(db.Integer, primary_key=True)

    nombre = db.Column(db.String(100), nullable=False)

    def getPermissions(self, es_super_admin):
        """
        Devuelve la lista de nombres de permisos asociados a este rol.

        Si el usuario es superadministrador (`es_super_admin=True`),
        se devuelven todos los permisos disponibles en el sistema.
        En caso contrario, solo los permisos vinculados a este rol.

        Args:
            es_super_admin (bool): Indica si el usuario es superadministrador.

        Returns:
            list[str]: Lista de nombres de permisos asociados al rol.
        """
        if es_super_admin:
            perms = Permission.listar_todos()
        else:
            role_perms = RolePermission.buscar_por(rol_id=self.id)
            perms = [
                role_perm.permiso for role_perm in role_perms
            ]  # Cambiado de .permission a .permiso
        return [perm.nombre for perm in perms]

    def __repr__(self):
        """
        Retorna una representación legible del rol, útil para depuración.

        Returns:
            str: Representación con el id y el nombre del rol.
        """

        return f"<Role(id={self.id}, nombre={self.nombre})>"


class Permission(BaseModel):
    """
    Modelo que representa un permiso del sistema.

    Cada permiso define una acción o capacidad específica que puede ser
    asignada a uno o varios roles. Los permisos se utilizan para controlar
    el acceso a funcionalidades dentro de la aplicación.
    """

    __tablename__ = "permissions"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        """
        Retorna una representación legible del permiso, útil para depuración.

        Returns:
            str: Representación con el id y el nombre del permiso.
        """

        return f"<Permission(id={self.id}, nombre={self.nombre})>"


class RolePermission(BaseModel):
    """
    Modelo intermedio que representa la relación muchos-a-muchos
    entre `Role` y `Permission`.

    Cada registro vincula un rol con un permiso específico, indicando
    qué acciones puede realizar un rol determinado dentro del sistema.
    """

    __tablename__ = "role_permissions"

    id = db.Column(db.Integer, primary_key=True)
    rol_id = db.Column(db.Integer, db.ForeignKey("roles.id"), nullable=False)
    permiso_id = db.Column(db.Integer, db.ForeignKey("permissions.id"), nullable=False)

    rol = db.relationship("Role", backref=db.backref("role_permissions", lazy=True))
    permiso = db.relationship(
        "Permission", backref=db.backref("role_permissions", lazy=True)
    )

    def __repr__(self):
        """
        Retorna una representación legible de la relación entre rol y permiso.

        Returns:
            str: Representación con el id, rol_id y permiso_id.
        """
        return f"<RolePermission(id={self.id}, rol_id={self.rol_id}, permiso_id={self.permiso_id})>"
