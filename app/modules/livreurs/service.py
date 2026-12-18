from abc import ABC, abstractmethod

from app.core.pagination import PageResponse
from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurResponse,
    LivreurUpdate,
)


class LivreurService(ABC):

    @abstractmethod
    def create(self, data: LivreurCreate) -> LivreurResponse:
        pass

    @abstractmethod
    def get_by_id(self, id: int) -> LivreurResponse:
        pass

    @abstractmethod
    def get_all(
        self,
        page: int = 1,
        size: int = 10,
        q: str | None = None,
        sort: str = "id"
    ) -> PageResponse[LivreurResponse]:
        pass

    @abstractmethod
    def update(self, id: int, data: LivreurUpdate) -> LivreurResponse:
        pass

    @abstractmethod
    def delete(self, id: int) -> None:
        pass
