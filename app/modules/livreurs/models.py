
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Livreur(Base):
    __tablename__ = "livreurs"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    nom: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    prenom: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    telephone: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    vehicule: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    # Foreign Key
    id_zone: Mapped[int] = mapped_column(
        ForeignKey("zones.id"),
        nullable=False
    )

    # Relations
    zone: Mapped["Zone"] = relationship(
        "Zone",
        back_populates="livreurs"
    )

    colis: Mapped[list["Colis"]] = relationship(
        "Colis",
        back_populates="livreur",
        passive_deletes="all"
    )
