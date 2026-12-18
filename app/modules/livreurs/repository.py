from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.livreurs.models import Livreur
from app.modules.colis.enums import Statut
from app.modules.colis.models import Colis


class LivreurRepository:

    SORT_FIELDS = {
        "id": Livreur.id,
        "nom": Livreur.nom,
        "prenom": Livreur.prenom,
        "telephone": Livreur.telephone,
        "vehicule": Livreur.vehicule,
        "id_zone": Livreur.id_zone,
    }

    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, id: int, *, for_update: bool = False) -> Livreur | None:
        return self.db.get(Livreur, id, with_for_update=for_update)

    def has_colis(self, id: int) -> bool:
        stmt = select(Colis.id).where(Colis.id_livreur == id)
        return bool(self.db.scalar(select(stmt.exists())))

    def has_undelivered_colis(self, id: int) -> bool:
        stmt = select(Colis.id).where(
            Colis.id_livreur == id, Colis.statut != Statut.LIVRE
        )
        return bool(self.db.scalar(select(stmt.exists())))

    def find_all(
        self,
        page: int = 1,
        size: int = 10,
        q: str | None = None,
        sort: str = "id"
    ) -> tuple[list[Livreur], int]:
        stmt = select(Livreur)
        if q:
            stmt = stmt.where(or_(
                Livreur.nom.ilike(f"%{q}%"),
                Livreur.prenom.ilike(f"%{q}%"),
                Livreur.telephone.ilike(f"%{q}%"),
            ))

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        column = self.SORT_FIELDS[sort.removeprefix("-")]
        stmt = stmt.order_by(
            column.desc() if sort.startswith("-") else column.asc(),
            Livreur.id.asc()
        )
        stmt = stmt.offset((page - 1) * size).limit(size)
        return list(self.db.scalars(stmt)), total

    def save(self, livreur: Livreur) -> Livreur:
        self.db.add(livreur)
        self.db.flush()
        return livreur

    def delete(self, livreur: Livreur) -> None:
        self.db.delete(livreur)
        self.db.flush()
