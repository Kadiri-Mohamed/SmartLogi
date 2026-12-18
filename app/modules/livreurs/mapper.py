from app.modules.livreurs.models import Livreur
from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurResponse,
    LivreurUpdate,
)


class LivreurMapper:

    @staticmethod
    def to_entity(data: LivreurCreate) -> Livreur:
        return Livreur(**data.model_dump())

    @staticmethod
    def to_response(livreur: Livreur) -> LivreurResponse:
        return LivreurResponse.model_validate(livreur)

    @staticmethod
    def update_entity(
        livreur: Livreur, data: LivreurUpdate
    ) -> Livreur:
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(livreur, key, value)
        return livreur
