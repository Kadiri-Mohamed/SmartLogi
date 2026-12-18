from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.destinataires.models import Destinataire
from app.modules.colis.models import Colis


class DestinataireRepository:

    SORT_FIELDS = {
        "id": Destinataire.id,
        "nom": Destinataire.nom,
        "prenom": Destinataire.prenom,
        "email": Destinataire.email,
        "telephone": Destinataire.telephone,
        "adresse": Destinataire.adresse,
    }

    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, id: int) -> Destinataire | None:
        return self.db.get(Destinataire, id)

    def has_colis(self, id: int) -> bool:
        stmt = select(Colis.id).where(Colis.id_destinataire == id)
        return bool(self.db.scalar(select(stmt.exists())))

    def find_all(
        self,
        page: int = 1,
        size: int = 10,
        q: str | None = None,
        sort: str = "id"
    ) -> tuple[list[Destinataire], int]:
        stmt = select(Destinataire)
        if q:
            stmt = stmt.where(or_(
                Destinataire.nom.ilike(f"%{q}%"),
                Destinataire.prenom.ilike(f"%{q}%"),
                Destinataire.email.ilike(f"%{q}%"),
            ))

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        column = self.SORT_FIELDS[sort.removeprefix("-")]
        stmt = stmt.order_by(
            column.desc() if sort.startswith("-") else column.asc(),
            Destinataire.id.asc()
        )
        stmt = stmt.offset((page - 1) * size).limit(size)
        return list(self.db.scalars(stmt)), total

    def save(self, destinataire: Destinataire) -> Destinataire:
        self.db.add(destinataire)
        self.db.flush()
        return destinataire

    def delete(self, destinataire: Destinataire) -> None:
        self.db.delete(destinataire)
        self.db.flush()
