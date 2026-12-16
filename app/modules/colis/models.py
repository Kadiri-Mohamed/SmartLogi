
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String,
    Text,
    Numeric,
    DateTime,
    ForeignKey,
    Enum as SQLEnum,
    CheckConstraint,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.colis.enums import Statut, Priorite


class Colis(Base):
    __tablename__ = "colis"

    __table_args__ = (
        CheckConstraint("poids > 0", name="ck_colis_poids_positif"),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    numero_suivi: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    poids: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    statut: Mapped[Statut] = mapped_column(
        SQLEnum(Statut, name="statut_enum"),
        default=Statut.CREE,
        nullable=False
    )

    priorite: Mapped[Priorite] = mapped_column(
        SQLEnum(Priorite, name="priorite_enum"),
        default=Priorite.NORMALE,
        nullable=False
    )

    ville_destination: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    chemin_preuve_livraison: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    # Foreign Keys

    id_client_expediteur: Mapped[int] = mapped_column(
        ForeignKey("clients_expediteurs.id"),
        nullable=False
    )

    id_destinataire: Mapped[int] = mapped_column(
        ForeignKey("destinataires.id"),
        nullable=False
    )

    id_zone: Mapped[int] = mapped_column(
        ForeignKey("zones.id"),
        nullable=False
    )

    id_livreur: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id"),
        nullable=True
    )

    # Relations

    client_expediteur: Mapped["ClientExpediteur"] = relationship(
        "ClientExpediteur",
        back_populates="colis"
    )

    destinataire: Mapped["Destinataire"] = relationship(
        "Destinataire",
        back_populates="colis"
    )

    zone: Mapped["Zone"] = relationship(
        "Zone",
        back_populates="colis"
    )

    livreur: Mapped["Livreur | None"] = relationship(
        "Livreur",
        back_populates="colis"
    )

    historiques: Mapped[list["HistoriqueLivraison"]] = relationship(
        "HistoriqueLivraison",
        back_populates="colis",
        cascade="all, delete-orphan",
        passive_deletes=True
    )


class HistoriqueLivraison(Base):
    __tablename__ = "historiques_livraison"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    id_colis: Mapped[int] = mapped_column(
        ForeignKey("colis.id", ondelete="CASCADE"),
        nullable=False
    )

    statut: Mapped[Statut] = mapped_column(
        SQLEnum(Statut, name="statut_enum"),
        nullable=False
    )

    date_changement: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    commentaire: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Relation
    colis: Mapped["Colis"] = relationship(
        "Colis",
        back_populates="historiques"
    )
