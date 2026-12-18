from abc import ABC, abstractmethod

from app.core.pagination import PageResponse
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate


class ClientService(ABC):

    @abstractmethod
    def create(self, data: ClientCreate) -> ClientResponse:
        pass

    @abstractmethod
    def get_by_id(self, id: int) -> ClientResponse:
        pass

    @abstractmethod
    def get_all(
        self,
        page: int = 1,
        size: int = 10,
        q: str | None = None,
        sort: str = "id"
    ) -> PageResponse[ClientResponse]:
        pass

    @abstractmethod
    def update(self, id: int, data: ClientUpdate) -> ClientResponse:
        pass

    @abstractmethod
    def delete(self, id: int) -> None:
        pass
