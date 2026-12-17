from src.core.db import db
from src.core.models.Base import BaseModel


class FeatureFlag(BaseModel):
    """
    Modelo que representa una bandera de funcionalidad (Feature Flag).

    Las feature flags permiten activar o desactivar dinámicamente
    características del sistema sin necesidad de desplegar nuevo código.
    También se utiliza para controlar el modo mantenimiento y mostrar
    mensajes personalizados a los usuarios.
    """

    __tablename__ = "feature_flags"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.String(255), nullable=True)
    esta_activa = db.Column(db.Boolean, default=False)
    # Campo para el mensaje de mantenimiento
    mensaje_mantenimiento = db.Column(db.Text, nullable=True)

    def __repr__(self):
        """
        Retorna una representación legible del feature flag, útil para depuración.

        Returns:
            str: Representación con el nombre y su estado de activación.
        """
        return f"<FeatureFlag {self.nombre}: {self.esta_activa}>"

    @classmethod
    def get_maintenance_mode(cls):
        """
        Obtiene la configuración del modo mantenimiento del sistema.

        Busca la flag con nombre "admin_maintenance_mode", que define
        si el sistema se encuentra en mantenimiento y su mensaje asociado.

        Returns:
            FeatureFlag | None: Instancia del feature flag si existe,
            o None si no está definida.
        """
        maintenance_flag = cls.buscar_por(nombre="admin_maintenance_mode")
        return maintenance_flag[0] if maintenance_flag else None

    @classmethod
    def is_maintenance_active(cls):
        """
        Verifica si el modo mantenimiento está actualmente activo.

        Returns:
            bool: True si la flag de mantenimiento existe y está activa, False en caso contrario.
        """
        maintenance_flag = cls.get_maintenance_mode()
        return maintenance_flag.esta_activa if maintenance_flag else False

    @classmethod
    def get_maintenance_message(cls):
        """
        Obtiene el mensaje personalizado asociado al modo mantenimiento.

        Returns:
            str | None: Mensaje de mantenimiento definido, o None si no existe.
        """
        maintenance_flag = cls.get_maintenance_mode()
        return maintenance_flag.mensaje_mantenimiento if maintenance_flag else None
