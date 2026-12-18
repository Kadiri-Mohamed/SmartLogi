from abc import ABC, abstractmethod

from app.core.pagination import PageResponse
from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)


class DestinataireService(ABC):

    @abstractmethod
    def create(self, data: DestinataireCreate) -> DestinataireResponse:
        pass

    @abstractmethod
    def get_by_id(self, id: int) -> DestinataireResponse:
        pass

    @abstractmethod
    def get_all(
        self,
        page: int = 1,
        size: int = 10,
        q: str | None = None,
        sort: str = "id"
    ) -> PageResponse[DestinataireResponse]:
        pass

    @abstractmethod
    def update(self, id: int, data: DestinataireUpdate) -> DestinataireResponse:
        pass

    @abstractmethod
    def delete(self, id: int) -> None:
        pass
