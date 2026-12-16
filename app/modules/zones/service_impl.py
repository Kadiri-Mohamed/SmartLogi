
from math import ceil

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import (
    NotFoundException,
    ConflictException,
    BusinessRuleException
)

from app.modules.zones.models import Zone
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.service import ZoneService
from app.modules.zones.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse
)


class ZoneServiceImpl(ZoneService):

    def __init__(
        self,
        repository: ZoneRepository,
        db: Session
    ):
        self.repository = repository
        self.db = db

    def create(self, data: ZoneCreate) -> ZoneResponse:

        if self.repository.find_by_code_postal(data.code_postal):
            raise ConflictException("Code postal déjà utilisé")

        zone = Zone(**data.model_dump())

        try:
            self.repository.save(zone)
            response = ZoneResponse.model_validate(zone)
            self.db.commit()
            return response

        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictException(
                "Impossible de créer la zone : conflit de données"
            ) from exc

        except Exception:
            self.db.rollback()
            raise

    def get_by_id(self, id: int) -> ZoneResponse:

        zone = self.repository.find_by_id(id)

        if zone is None:
            raise NotFoundException("Zone introuvable")

        return ZoneResponse.model_validate(zone)

    def get_all(
        self,
        page: int = 1,
        size: int = 10,
        q: str | None = None
    ) -> dict:

        zones, total = self.repository.find_all(page, size, q)

        return {
            "items": [
                ZoneResponse.model_validate(zone)
                for zone in zones
            ],
            "total": total,
            "page": page,
            "size": size,
            "pages": ceil(total / size)
        }

    def update(
        self, id: int, data: ZoneUpdate
    ) -> ZoneResponse:

        zone = self.repository.find_by_id(id)

        if zone is None:
            raise NotFoundException("Zone introuvable")

        updates = data.model_dump(exclude_unset=True)

        if any(value is None for value in updates.values()):
            raise BusinessRuleException(
                "Les champs de la zone ne peuvent pas être null"
            )

        if "code_postal" in updates:
            existing = self.repository.find_by_code_postal(
                updates["code_postal"]
            )

            if existing and existing.id != id:
                raise ConflictException("Code postal déjà utilisé")

        try:
            for key, value in updates.items():
                setattr(zone, key, value)

            self.repository.save(zone)
            response = ZoneResponse.model_validate(zone)
            self.db.commit()

            return response

        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictException(
                "Impossible de modifier la zone : conflit de données"
            ) from exc

        except Exception:
            self.db.rollback()
            raise

    def delete(self, id: int) -> None:

        zone = self.repository.find_by_id(id)

        if zone is None:
            raise NotFoundException("Zone introuvable")

        if zone.livreurs or zone.colis:
            raise ConflictException(
                "Impossible de supprimer une zone liée à des livreurs ou colis"
            )

        try:
            self.repository.delete(zone)
            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictException(
                "Cette zone est utilisée"
            ) from exc

        except Exception:
            self.db.rollback()
            raise
