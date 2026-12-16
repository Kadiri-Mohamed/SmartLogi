
from sqlalchemy import select, or_, func
from sqlalchemy.orm import Session

from app.modules.zones.models import Zone


class ZoneRepository:

    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, id: int) -> Zone | None:
        return self.db.get(Zone, id)

    def find_by_code_postal(
        self, code_postal: str
    ) -> Zone | None:
        stmt = select(Zone).where(
            Zone.code_postal == code_postal
        )
        return self.db.scalars(stmt).first()

    def find_all(
        self,
        page: int = 1,
        size: int = 10,
        q: str | None = None
    ) -> tuple[list[Zone], int]:

        stmt = select(Zone)

        if q:
            stmt = stmt.where(
                or_(
                    Zone.nom.ilike(f"%{q}%"),
                    Zone.code_postal.ilike(f"%{q}%")
                )
            )

        count_stmt = select(func.count()).select_from(
            stmt.subquery()
        )

        total = self.db.scalar(count_stmt) or 0

        stmt = (
            stmt.order_by(Zone.id)
            .offset((page - 1) * size)
            .limit(size)
        )

        zones = list(self.db.scalars(stmt).all())

        return zones, total

    def save(self, zone: Zone) -> Zone:
        self.db.add(zone)
        self.db.flush()
        return zone

    def delete(self, zone: Zone) -> None:
        self.db.delete(zone)
        self.db.flush()
