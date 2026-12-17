from datetime import datetime
import hashlib
from src.web import db


class BaseModel(db.Model):
    """Clase abstracta que proporciona operaciones CRUD para los modelos"""

    __abstract__ = True
    __paginates__ = False
    __paginates_per_page__ = 25

    id = db.Column(db.Integer, primary_key=True, unique=True)
    creado = db.Column(db.DateTime, default=datetime.utcnow)
    actualizado = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    content_hash = db.Column(db.String(64), unique=True, nullable=True, index=True)

    @classmethod
    def crear(cls, **kwargs) -> object:
        """Crea un nuevo objeto y guardarlo en la base de datos

        Params:
            kwargs: atributos del objeto a crear

        Returns:
            object: objeto creado
        """
        content_hash = cls.calculate_content_hash(**kwargs)
        if content_hash != None and cls.existe(content_hash=content_hash):
            return cls.get(content_hash=content_hash)

        instance = cls(**kwargs)
        instance.content_hash = content_hash

        db.session.add(instance)
        db.session.commit()
        return instance

    def update(self, **kwargs) -> None:
        """Actualiza los atributos del objeto y guarda los cambios en la base de datos

        Params:
            kwargs: atributos a actualizar
        """
        for key, value in kwargs.items():
            setattr(self, key, value)
        db.session.commit()
        return self

    def borrado_logico(self) -> None:
        """Marca el objeto como borrado sin eliminarlo de la base de datos"""
        if hasattr(self, "deleted"):
            self.deleted = True
            db.session.commit()
        else:
            raise AttributeError(
                "El modelo no tiene el atributo 'deleted' para borrado lógico."
            )

    def borrado_fisico(self) -> None:
        """Elimina el objeto de la base de datos"""
        db.session.delete(self)
        db.session.commit()

    @classmethod
    def get(cls, **kwargs) -> object:
        """Busca un objeto por los parametros dados

        Params:
            kwargs: atributos a filtrar
        Returns:
            object: objeto encontrado
        """
        query = db.session.query(cls).filter_by(**kwargs)
        if hasattr(cls, "deleted"):
            query = query.filter_by(deleted=False)
        return query.first()

    @classmethod
    def map_id(cls, ids: list, **kwargs) -> list:
        """Obtiene múltiples objetos por una lista de IDs.
        Ignora los borrados lógicos si el modelo tiene el campo 'deleted'.

        Params:
            ids (list): lista de IDs
        Returns:
            list: lista de objetos encontrados
        """
        query = db.session.query(cls).filter(cls.id.in_(ids))
        if hasattr(cls, "deleted"):
            query = query.filter_by(deleted=False)

        if kwargs.get("paginate", False):
            page = kwargs.get("page", 1)
            per_page = kwargs.get("per_page", cls.__paginates_per_page__)
            return query.paginate(page=page, per_page=per_page)
        return query.all()

    @classmethod
    def existe(cls, **kwargs) -> bool:
        """Verifica si existe un objeto que coincida con los filtros dados.
        Ignora los borrados lógicos si el modelo tiene el campo 'deleted'.

        Params:
            kwargs: atributos a filtrar
        Returns:
            bool: True si existe, False si no
        """
        query = db.session.query(cls).filter_by(**kwargs)
        if hasattr(cls, "deleted"):
            query = query.filter_by(deleted=False)
        return db.session.query(query.exists()).scalar()

    @classmethod
    def listar_todos(cls, **kwargs) -> list:
        """Obtiene todas las filas del modelo. Ignora los borrados lógicos si el modelo tiene el campo 'deleted'

        Params:
            order_by: atributo para ordenar los resultados
            order: asc o desc
            paginate: True para paginar los resultados
            page: numero de la pagina
            kwargs adicionales: atributos a filtrar

        Returns:
            list: lista de objetos (objeto pagination si paginate=True)
        """
        blacklist = getattr(cls, "__filter_blacklist__", [])

        # Extraigo order_by y order si están
        order_by = kwargs.pop("order_by", "id")
        order = kwargs.pop("order", "asc")
        paginate = kwargs.pop("paginate", False)
        page = kwargs.pop("page", 1)

        safe_kwargs = {k: v for k, v in kwargs.items() if k not in blacklist}

        query = db.session.query(cls)
        for key, value in safe_kwargs.items():
            if value is not None and value != "":
                column = getattr(cls, key, None)
                if column is not None:
                    # Para strings
                    if isinstance(value, str):
                        query = query.filter(column.ilike(f"%{value}%"))
                    else:
                        # Para no strings
                        query = query.filter(column == value)

        query = query.order_by(getattr(getattr(cls, order_by), order)())
        if hasattr(cls, "deleted"):
            query = query.filter_by(deleted=False)
        if cls.__paginates__ and paginate:
            ## Paginación con atributos de clase __paginates__ (bool), __paginates_per_page__ (int)
            ## parametro page incluido en kwargs, default 1
            return query.paginate(page=page, per_page=cls.__paginates_per_page__)

        return query.all()

    @classmethod
    def buscar_por(cls, **kwargs) -> list:
        """
        Busca objetos que coincidan con los filtros dados.
        Ignora los borrados lógicos si el modelo tiene el campo 'deleted'.

        Params:
            order_by: atributo para ordenar los resultados
            order: asc o desc
            paginate: True para paginar los resultados
            page: numero de la pagina
            kwargs adicionales: atributos a filtrar

        Returns:
            list: lista de objetos
        """
        blacklist = getattr(cls, "__filter_blacklist__", [])

        # Extraigo order_by y order si están
        order_by = kwargs.pop("order_by", "id")
        order = kwargs.pop("order", "asc")
        paginate = kwargs.pop("paginate", False)
        page = kwargs.pop("page", 1)

        safe_kwargs = {k: v for k, v in kwargs.items() if k not in blacklist}

        query = db.session.query(cls).filter_by(**safe_kwargs)
        query = query.order_by(getattr(getattr(cls, order_by), order)())

        if order_by:
            query = query.order_by(getattr(getattr(cls, order_by), order)())

        if hasattr(cls, "deleted"):
            query = query.filter_by(deleted=False)
        if cls.__paginates__ and paginate:
            ## Paginación con atributos de clase __paginates__ (bool), __paginates_per_page__ (int)
            ## parametro page incluido en kwargs, default 1
            return query.paginate(page=page, per_page=cls.__paginates_per_page__)

        return query.all()

    @classmethod
    def calculate_content_hash(cls, **kwargs) -> str:
        """
        Calcula el hash del contenido del objeto y retorna el valor hasheado.
        Usa una lista de atributos clave para calcular el hash.
        """
        hash_values = []
        if not hasattr(cls, "__content_hash_attrs__"):
            return None

        for attr in cls.__content_hash_attrs__:
            value = kwargs.get(attr)
            if value is not None:
                hash_values.append(str(value))
        return hashlib.sha256("".join(hash_values).encode()).hexdigest()

    def __repr__(self):
        return f"<{self.__class__.__name__} id={self.id}>"
