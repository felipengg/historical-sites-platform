from minio import Minio


class Storage:
    def __init__(self, app=None):
        self._client = None
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        try:
            print(
                "Initializing Minio client with endpoint:", app.config["MINIO_SERVER"]
            )
            self._client = Minio(
                endpoint=app.config["MINIO_SERVER"],
                access_key=app.config["MINIO_ACCESS_KEY"],
                secret_key=app.config["MINIO_SECRET_KEY"],
                secure=app.config.get("MINIO_SECURE", True),
            )
            buckets = self._client.list_buckets()
            print("Buckets:", [bucket.name for bucket in buckets])
        except Exception as e:
            print(f"Error initializing Minio client: {e}")
            print("Server:", app.config["MINIO_SERVER"])
            print("Access Key:", app.config["MINIO_ACCESS_KEY"])
            print("Secret Key:", app.config["MINIO_SECRET_KEY"])
            print("Secure:", app.config.get("MINIO_SECURE"))
            self._client = None

        if app.config.get("MINIO_AUTO_WIPE", False):
            self.wipe(app.config["MINIO_BUCKET"])

        app.storage = self._client

        return app

    def wipe(self, bucket):
        """Delete all objects in the bucket. Safe for dev environment."""
        if not self._client:
            print("Storage not initialized. Cannot wipe.")
            return

        if not self._client.list_buckets():
            print("No buckets to wipe.")
            return

        objects_to_delete = self._client.list_objects(bucket, recursive=True)
        for obj in objects_to_delete:
            try:
                self._client.remove_object(bucket, obj.object_name)
            except Exception as err:
                print(f"Error deleting object {obj.object_name}: {err}")


storage = Storage()
