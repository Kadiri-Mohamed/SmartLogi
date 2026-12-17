
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.pagination import PageResponse, paginate
from app.core.exceptions import BusinessRuleException

from app.modules.zones.repository import ZoneRepository
from app.modules.zones.service import ZoneService
from app.modules.zones.mapper import ZoneMapper

from app.modules.zones.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse
)

from app.modules.zones.exceptions import (
    ZoneNotFoundException,
    ZoneAlreadyExistsException,
    ZoneInUseException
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

        existing = self.repository.find_by_code_postal(
            data.code_postal
        )

        if existing:
            raise ZoneAlreadyExistsException()

        zone = ZoneMapper.to_entity(data)

        try:
            self.repository.save(zone)

            response = ZoneMapper.to_response(zone)

            self.db.commit()

            return response

        except IntegrityError as exc:
            self.db.rollback()
            raise ZoneAlreadyExistsException() from exc

        except Exception:
            self.db.rollback()
            raise

    def get_by_id(self, id: int) -> ZoneResponse:

        zone = self.repository.find_by_id(id)

        if zone is None:
            raise ZoneNotFoundException()

        return ZoneMapper.to_response(zone)

    def get_all(
        self,
        page: int = 1,
        size: int = 10,
        q: str | None = None,
        sort: str = "id"
    ) -> PageResponse[ZoneResponse]:

        if page < 1 or not 1 <= size <= 100:
            raise BusinessRuleException(
                "Paramètres de pagination invalides"
            )

        field = sort.removeprefix("-")

        if field not in ZoneRepository.SORT_FIELDS:
            raise BusinessRuleException(
                "Champ de tri invalide"
            )

        zones, total = self.repository.find_all(
            page, size, q, sort
        )

        items = [
            ZoneMapper.to_response(zone)
            for zone in zones
        ]

        return paginate(
            items=items,
            total=total,
            page=page,
            size=size
        )

    def update(
        self,
        id: int,
        data: ZoneUpdate
    ) -> ZoneResponse:

        zone = self.repository.find_by_id(id)

        if zone is None:
            raise ZoneNotFoundException()

        updates = data.model_dump(exclude_unset=True)

        if any(value is None for value in updates.values()):
            raise BusinessRuleException(
                "Les champs ne peuvent pas être null"
            )

        if "code_postal" in updates:

            existing = self.repository.find_by_code_postal(
                updates["code_postal"]
            )

            if existing and existing.id != id:
                raise ZoneAlreadyExistsException()

        try:
            ZoneMapper.update_entity(zone, data)

            self.repository.save(zone)

            response = ZoneMapper.to_response(zone)

            self.db.commit()

            return response

        except IntegrityError as exc:
            self.db.rollback()
            raise ZoneAlreadyExistsException() from exc

        except Exception:
            self.db.rollback()
            raise

    def delete(self, id: int) -> None:

        zone = self.repository.find_by_id(id)

        if zone is None:
            raise ZoneNotFoundException()

        if zone.livreurs or zone.colis:
            raise ZoneInUseException()

        try:
            self.repository.delete(zone)

            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()
            raise ZoneInUseException() from exc

        except Exception:
            self.db.rollback()
            raise
