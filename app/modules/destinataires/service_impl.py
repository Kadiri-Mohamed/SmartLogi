from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleException
from app.core.pagination import PageResponse, paginate, validate_pagination
from app.modules.destinataires.exceptions import (
    DestinataireInUseException,
    DestinataireNotFoundException,
)
from app.modules.destinataires.mapper import DestinataireMapper
from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)
from app.modules.destinataires.service import DestinataireService


class DestinataireServiceImpl(DestinataireService):

    def __init__(self, repository: DestinataireRepository, db: Session):
        self.repository = repository
        self.db = db

    def _get_destinataire(self, id: int) -> Destinataire:
        destinataire = self.repository.find_by_id(id)
        if destinataire is None:
            raise DestinataireNotFoundException()
        return destinataire

    def _save(self, destinataire: Destinataire) -> DestinataireResponse:
        try:
            self.repository.save(destinataire)
            response = DestinataireMapper.to_response(destinataire)
            self.db.commit()
            return response
        except IntegrityError as exc:
            self.db.rollback()
            raise BusinessRuleException("Données du destinataire invalides") from exc
        except Exception:
            self.db.rollback()
            raise

    def create(self, data: DestinataireCreate) -> DestinataireResponse:
        return self._save(DestinataireMapper.to_entity(data))

    def get_by_id(self, id: int) -> DestinataireResponse:
        return DestinataireMapper.to_response(self._get_destinataire(id))

    def get_all(
        self,
        page: int = 1,
        size: int = 10,
        q: str | None = None,
        sort: str = "id"
    ) -> PageResponse[DestinataireResponse]:
        validate_pagination(page, size, sort, self.repository.SORT_FIELDS)
        destinataires, total = self.repository.find_all(page, size, q, sort)
        items = [
            DestinataireMapper.to_response(destinataire)
            for destinataire in destinataires
        ]
        return paginate(items, total, page, size)

    def update(self, id: int, data: DestinataireUpdate) -> DestinataireResponse:
        destinataire = self._get_destinataire(id)
        updates = data.model_dump(exclude_unset=True)
        if any(value is None for value in updates.values()):
            raise BusinessRuleException("Les champs ne peuvent pas être null")

        return self._save(DestinataireMapper.update_entity(destinataire, data))

    def delete(self, id: int) -> None:
        destinataire = self._get_destinataire(id)
        if self.repository.has_colis(id):
            raise DestinataireInUseException()

        try:
            self.repository.delete(destinataire)
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise DestinataireInUseException() from exc
        except Exception:
            self.db.rollback()
            raise
