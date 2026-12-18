from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleException
from app.core.pagination import PageResponse, paginate, validate_pagination
from app.modules.livreurs.exceptions import (
    LivreurInUseException,
    LivreurNotFoundException,
    LivreurZoneConflictException,
)
from app.modules.livreurs.mapper import LivreurMapper
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurResponse,
    LivreurUpdate,
)
from app.modules.livreurs.service import LivreurService
from app.modules.zones.exceptions import ZoneNotFoundException
from app.modules.zones.repository import ZoneRepository


class LivreurServiceImpl(LivreurService):

    def __init__(
        self, repository: LivreurRepository, zone_repository: ZoneRepository, db: Session
    ):
        self.zone_repository = zone_repository
        self.repository = repository
        self.db = db

    def _get_livreur(self, id: int, *, for_update: bool = False) -> Livreur:
        livreur = self.repository.find_by_id(id, for_update=for_update)
        if livreur is None:
            raise LivreurNotFoundException()
        return livreur

    def _check_zone(self, id_zone: int) -> None:
        if self.zone_repository.find_by_id(id_zone) is None:
            raise ZoneNotFoundException()

    def _save(self, livreur: Livreur) -> LivreurResponse:
        try:
            self.repository.save(livreur)
            response = LivreurMapper.to_response(livreur)
            self.db.commit()
            return response
        except IntegrityError as exc:
            self.db.rollback()
            raise ZoneNotFoundException() from exc
        except Exception:
            self.db.rollback()
            raise

    def create(self, data: LivreurCreate) -> LivreurResponse:
        self._check_zone(data.id_zone)
        return self._save(LivreurMapper.to_entity(data))

    def get_by_id(self, id: int) -> LivreurResponse:
        return LivreurMapper.to_response(self._get_livreur(id))

    def get_all(
        self,
        page: int = 1,
        size: int = 10,
        q: str | None = None,
        sort: str = "id"
    ) -> PageResponse[LivreurResponse]:
        validate_pagination(page, size, sort, self.repository.SORT_FIELDS)
        livreurs, total = self.repository.find_all(page, size, q, sort)
        items = [LivreurMapper.to_response(livreur) for livreur in livreurs]
        return paginate(items, total, page, size)

    def update(self, id: int, data: LivreurUpdate) -> LivreurResponse:
        livreur = self._get_livreur(id, for_update=True)
        updates = data.model_dump(exclude_unset=True)
        if any(value is None for value in updates.values()):
            raise BusinessRuleException("Les champs ne peuvent pas être null")

        if data.id_zone is not None and data.id_zone != livreur.id_zone:
            self._check_zone(data.id_zone)
            if self.repository.has_undelivered_colis(id):
                raise LivreurZoneConflictException()

        return self._save(LivreurMapper.update_entity(livreur, data))

    def delete(self, id: int) -> None:
        livreur = self._get_livreur(id, for_update=True)
        if self.repository.has_colis(id):
            raise LivreurInUseException()

        try:
            self.repository.delete(livreur)
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise LivreurInUseException() from exc
        except Exception:
            self.db.rollback()
            raise
