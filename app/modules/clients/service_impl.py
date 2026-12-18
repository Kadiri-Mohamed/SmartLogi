from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleException
from app.core.pagination import PageResponse, paginate, validate_pagination
from app.modules.clients.exceptions import (
    ClientAlreadyExistsException,
    ClientInUseException,
    ClientNotFoundException,
)
from app.modules.clients.mapper import ClientMapper
from app.modules.clients.models import ClientExpediteur
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate
from app.modules.clients.service import ClientService


class ClientServiceImpl(ClientService):

    def __init__(self, repository: ClientRepository, db: Session):
        self.repository = repository
        self.db = db

    def _get_client(self, id: int) -> ClientExpediteur:
        client = self.repository.find_by_id(id)
        if client is None:
            raise ClientNotFoundException()
        return client

    def _save(self, client: ClientExpediteur) -> ClientResponse:
        try:
            self.repository.save(client)
            response = ClientMapper.to_response(client)
            self.db.commit()
            return response
        except IntegrityError as exc:
            self.db.rollback()
            raise ClientAlreadyExistsException() from exc
        except Exception:
            self.db.rollback()
            raise

    def create(self, data: ClientCreate) -> ClientResponse:
        if self.repository.find_by_email(data.email):
            raise ClientAlreadyExistsException()
        return self._save(ClientMapper.to_entity(data))

    def get_by_id(self, id: int) -> ClientResponse:
        return ClientMapper.to_response(self._get_client(id))

    def get_all(
        self,
        page: int = 1,
        size: int = 10,
        q: str | None = None,
        sort: str = "id"
    ) -> PageResponse[ClientResponse]:
        validate_pagination(page, size, sort, self.repository.SORT_FIELDS)
        clients, total = self.repository.find_all(page, size, q, sort)
        items = [ClientMapper.to_response(client) for client in clients]
        return paginate(items, total, page, size)

    def update(self, id: int, data: ClientUpdate) -> ClientResponse:
        client = self._get_client(id)
        updates = data.model_dump(exclude_unset=True)
        if any(value is None for value in updates.values()):
            raise BusinessRuleException("Les champs ne peuvent pas être null")

        if data.email is not None and data.email != client.email:
            if self.repository.find_by_email(data.email):
                raise ClientAlreadyExistsException()

        return self._save(ClientMapper.update_entity(client, data))

    def delete(self, id: int) -> None:
        client = self._get_client(id)
        if self.repository.has_colis(id):
            raise ClientInUseException()

        try:
            self.repository.delete(client)
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ClientInUseException() from exc
        except Exception:
            self.db.rollback()
            raise
