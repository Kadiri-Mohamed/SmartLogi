
from abc import ABC, abstractmethod

from app.core.pagination import PageResponse

from app.modules.zones.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse
)


class ZoneService(ABC):

    @abstractmethod
    def create(self, data: ZoneCreate) -> ZoneResponse:
        pass

    @abstractmethod
    def get_by_id(self, id: int) -> ZoneResponse:
        pass

    @abstractmethod
    def get_all(
        self,
        page: int = 1,
        size: int = 10,
        q: str | None = None,
        sort: str = "id"
    ) -> PageResponse[ZoneResponse]:
        pass

    @abstractmethod
    def update(
        self,
        id: int,
        data: ZoneUpdate
    ) -> ZoneResponse:
        pass

    @abstractmethod
    def delete(self, id: int) -> None:
        pass
