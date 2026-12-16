
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Zone(Base):
    __tablename__ = "zones"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    nom: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    code_postal: Mapped[str] = mapped_column(
        String(10),
        unique=True,
        nullable=False
    )

    # Relations
    livreurs: Mapped[list["Livreur"]] = relationship(
        "Livreur",
        back_populates="zone",
        passive_deletes="all"
    )

    colis: Mapped[list["Colis"]] = relationship(
        "Colis",
        back_populates="zone",
        passive_deletes="all"
    )
