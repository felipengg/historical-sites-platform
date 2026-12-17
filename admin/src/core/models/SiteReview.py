from src.core.db import db
from src.core.models.Base import BaseModel


class SiteReview(BaseModel):
    __tablename__ = "reviews"
    __paginates__ = True

    from src.core.models.SitioHistorico import HistoricSite

    site_id = db.Column(db.Integer, db.ForeignKey(HistoricSite.id), nullable=False)

    # Usuario OAuth (opcional, para usuarios públicos)
    oauth_user_id = db.Column(
        db.Integer, db.ForeignKey("oauth_users.id"), nullable=True
    )

    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=False)

    created_at = db.Column(
        db.DateTime, nullable=False, default=db.func.current_timestamp()
    )

    # Campos para moderación
    estado = db.Column(
        db.String(20), default="Pendiente", nullable=False
    )  # Pendiente, Aprobada, Rechazada
    motivo_rechazo = db.Column(db.String(200), nullable=True)
    moderado_por = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    fecha_moderacion = db.Column(db.DateTime, nullable=True)

    # Relaciones
    oauth_user = db.relationship("OAuthUser", back_populates="reviews")
    site = db.relationship("HistoricSite", backref="reviews")
    moderador = db.relationship("User", foreign_keys=[moderado_por])
    
    def update(self, **kwargs) -> None:
        super().update(**kwargs)
        self.estado = "Pendiente"
        db.session.commit()

    def aprobar(self, user_id):
        """Aprueba la reseña"""
        from datetime import datetime

        self.estado = "Aprobada"
        self.moderado_por = user_id
        self.fecha_moderacion = datetime.now()
        self.motivo_rechazo = None
        db.session.commit()

    def rechazar(self, user_id, motivo):
        """Rechaza la reseña con un motivo"""
        from datetime import datetime

        if not motivo or len(motivo.strip()) == 0:
            raise ValueError("El motivo de rechazo es obligatorio")
        if len(motivo) > 200:
            raise ValueError("El motivo de rechazo no puede superar los 200 caracteres")

        self.estado = "Rechazada"
        self.motivo_rechazo = motivo
        self.moderado_por = user_id
        self.fecha_moderacion = datetime.now()
        db.session.commit()
    
    @classmethod
    def can_review(cls, site_id, oauth_user_id):
        review = (
            SiteReview.query
                .filter(
                    SiteReview.site_id == site_id,
                    SiteReview.oauth_user_id == oauth_user_id,
                    SiteReview.estado.in_(["Pendiente", "Aprobada"])
                )
                .first()
        )

        if review:
            return {
                "result": False,
                "reason": f"Ya tienes una reseña {review.estado}."
            }

        return {"result": True, "reason": None}

    def __repr__(self):
        return f"<SiteReview id={self.id}, site_id={self.site_id}, rating={self.rating}, estado={self.estado}>"
