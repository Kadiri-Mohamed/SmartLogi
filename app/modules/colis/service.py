from abc import ABC, abstractmethod
from typing import BinaryIO

from app.core.pagination import PageResponse
from app.modules.colis.schemas import (
    ColisAffectation,
    ColisCreate,
    ColisFilters,
    ColisResponse,
    ColisStatutUpdate,
    ColisUpdate,
    HistoriqueResponse,
)


class ColisService(ABC):

    @abstractmethod
    def create(self, data: ColisCreate) -> ColisResponse:
        pass

    @abstractmethod
    def get_by_id(self, id: int) -> ColisResponse:
        pass

    @abstractmethod
    def get_by_numero_suivi(self, numero_suivi: str) -> ColisResponse:
        pass

    @abstractmethod
    def get_all(
        self,
        filters: ColisFilters,
        page: int = 1,
        size: int = 10,
        sort: str = "id"
    ) -> PageResponse[ColisResponse]:
        pass

    @abstractmethod
    def assign_livreur(self, id: int, data: ColisAffectation) -> ColisResponse:
        pass

    @abstractmethod
    def update_status(self, id: int, data: ColisStatutUpdate) -> ColisResponse:
        pass

    @abstractmethod
    def get_history(self, id: int) -> list[HistoriqueResponse]:
        pass

    @abstractmethod
    def upload_proof(
        self, id: int, file: BinaryIO, content_type: str | None
    ) -> ColisResponse:
        pass

    @abstractmethod
    def update(self, id: int, data: ColisUpdate) -> ColisResponse:
        pass

    @abstractmethod
    def delete(self, id: int) -> None:
        pass
