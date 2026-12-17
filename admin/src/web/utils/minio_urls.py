from flask import current_app
from datetime import timedelta


def get_presigned_url(path: str, expires=3600):
    """
    Devuelve una URL pública temporal para un objeto de MinIO.
    """
    if not path:
        return None

    client = current_app.storage
    bucket = current_app.config["MINIO_BUCKET"]

    expires_td = timedelta(seconds=expires)

    return client.presigned_get_object(bucket, path, expires=expires_td)
