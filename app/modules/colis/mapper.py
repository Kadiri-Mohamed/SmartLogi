from app.modules.colis.enums import Statut
from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.colis.schemas import (
    ColisCreate,
    ColisResponse,
    ColisUpdate,
    HistoriqueResponse,
)


class ColisMapper:

    @staticmethod
    def to_entity(data: ColisCreate, numero_suivi: str) -> Colis:
        return Colis(
            **data.model_dump(),
            numero_suivi=numero_suivi,
            statut=Statut.CREE,
        )

    @staticmethod
    def to_response(colis: Colis) -> ColisResponse:
        return ColisResponse.model_validate(colis)

    @staticmethod
    def to_history_response(historique: HistoriqueLivraison) -> HistoriqueResponse:
        return HistoriqueResponse.model_validate(historique)

    @staticmethod
    def update_entity(colis: Colis, data: ColisUpdate) -> Colis:
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(colis, key, value)
        return colis
