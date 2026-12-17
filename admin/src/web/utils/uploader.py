# src/web/utils/uploader.py

from io import BytesIO
from uuid import uuid4
from flask import current_app


def upload(storage, file, prefix="uploads/"):
    """
    Sube un archivo a MinIO usando el cliente 'storage'.

    storage: current_app.storage
    file: request.files["..."]
    prefix: carpeta donde guardar (ej: 'sites/', 'avatars/', etc)
    """
    bucket_name = current_app.config["MINIO_BUCKET"]

    # Leer archivo
    data = file.read()
    size = len(data)

    if size > 5 * 1024 * 1024:
        raise ValueError("Archivo supera los 5 MB")

    # Extensión segura
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else "bin"

    allowed_exts = {"jpg", "jpeg", "png", "webp"}
    if ext not in allowed_exts:
        raise ValueError("Formato no permitido")

    # Nombre único
    object_name = f"{prefix}{uuid4().hex}.{ext}"

    # Subir a MinIO
    storage.put_object(
        bucket_name=bucket_name,
        object_name=object_name,
        data=BytesIO(data),
        length=size,
        content_type=file.content_type,
    )

    return object_name
