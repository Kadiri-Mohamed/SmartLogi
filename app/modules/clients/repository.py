from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.clients.models import ClientExpediteur
from app.modules.colis.models import Colis


class ClientRepository:

    SORT_FIELDS = {
        "id": ClientExpediteur.id,
        "nom": ClientExpediteur.nom,
        "prenom": ClientExpediteur.prenom,
        "email": ClientExpediteur.email,
        "telephone": ClientExpediteur.telephone,
        "adresse": ClientExpediteur.adresse,
    }

    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, id: int) -> ClientExpediteur | None:
        return self.db.get(ClientExpediteur, id)

    def find_by_email(self, email: str) -> ClientExpediteur | None:
        stmt = select(ClientExpediteur).where(ClientExpediteur.email == email)
        return self.db.scalar(stmt)

    def has_colis(self, id: int) -> bool:
        stmt = select(Colis.id).where(Colis.id_client_expediteur == id)
        return bool(self.db.scalar(select(stmt.exists())))

    def find_all(
        self,
        page: int = 1,
        size: int = 10,
        q: str | None = None,
        sort: str = "id"
    ) -> tuple[list[ClientExpediteur], int]:
        stmt = select(ClientExpediteur)
        if q:
            stmt = stmt.where(or_(
                ClientExpediteur.nom.ilike(f"%{q}%"),
                ClientExpediteur.prenom.ilike(f"%{q}%"),
                ClientExpediteur.email.ilike(f"%{q}%"),
            ))

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        column = self.SORT_FIELDS[sort.removeprefix("-")]
        stmt = stmt.order_by(
            column.desc() if sort.startswith("-") else column.asc(),
            ClientExpediteur.id.asc()
        )
        stmt = stmt.offset((page - 1) * size).limit(size)
        return list(self.db.scalars(stmt)), total

    def save(self, client: ClientExpediteur) -> ClientExpediteur:
        self.db.add(client)
        self.db.flush()
        return client

    def delete(self, client: ClientExpediteur) -> None:
        self.db.delete(client)
        self.db.flush()
