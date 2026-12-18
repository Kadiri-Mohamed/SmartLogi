from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.colis.enums import Priorite, Statut
from app.modules.colis.models import Colis, HistoriqueLivraison


class ColisRepository:

    SORT_FIELDS = {
        "id": Colis.id,
        "numero_suivi": Colis.numero_suivi,
        "poids": Colis.poids,
        "statut": Colis.statut,
        "priorite": Colis.priorite,
        "ville_destination": Colis.ville_destination,
        "date_creation": Colis.date_creation,
        "id_client_expediteur": Colis.id_client_expediteur,
        "id_destinataire": Colis.id_destinataire,
        "id_zone": Colis.id_zone,
        "id_livreur": Colis.id_livreur,
    }

    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, id: int, *, for_update: bool = False) -> Colis | None:
        return self.db.get(Colis, id, with_for_update=for_update)

    def find_by_numero_suivi(self, numero_suivi: str) -> Colis | None:
        return self.db.scalar(select(Colis).where(Colis.numero_suivi == numero_suivi))

    def find_all(
        self,
        page: int = 1,
        size: int = 10,
        sort: str = "id",
        q: str | None = None,
        statut: Statut | None = None,
        priorite: Priorite | None = None,
        id_zone: int | None = None,
        id_livreur: int | None = None,
        ville_destination: str | None = None
    ) -> tuple[list[Colis], int]:
        stmt = select(Colis)
        if q:
            stmt = stmt.where(Colis.numero_suivi.ilike(f"%{q}%"))
        if statut is not None:
            stmt = stmt.where(Colis.statut == statut)
        if priorite is not None:
            stmt = stmt.where(Colis.priorite == priorite)
        if id_zone is not None:
            stmt = stmt.where(Colis.id_zone == id_zone)
        if id_livreur is not None:
            stmt = stmt.where(Colis.id_livreur == id_livreur)
        if ville_destination:
            stmt = stmt.where(
                func.lower(Colis.ville_destination) == ville_destination.lower()
            )

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        column = self.SORT_FIELDS[sort.removeprefix("-")]
        stmt = stmt.order_by(
            column.desc() if sort.startswith("-") else column.asc(),
            Colis.id.asc()
        )
        stmt = stmt.offset((page - 1) * size).limit(size)
        return list(self.db.scalars(stmt)), total

    def save(self, colis: Colis) -> Colis:
        self.db.add(colis)
        self.db.flush()
        return colis

    def save_history(self, historique: HistoriqueLivraison) -> None:
        self.db.add(historique)
        self.db.flush()

    def find_history(self, id_colis: int) -> list[HistoriqueLivraison]:
        stmt = (
            select(HistoriqueLivraison)
            .where(HistoriqueLivraison.id_colis == id_colis)
            .order_by(HistoriqueLivraison.date_changement, HistoriqueLivraison.id)
        )
        return list(self.db.scalars(stmt))

    def delete(self, colis: Colis) -> None:
        self.db.delete(colis)
        self.db.flush()
