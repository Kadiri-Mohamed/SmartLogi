from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)


class DestinataireMapper:

    @staticmethod
    def to_entity(data: DestinataireCreate) -> Destinataire:
        return Destinataire(**data.model_dump())

    @staticmethod
    def to_response(destinataire: Destinataire) -> DestinataireResponse:
        return DestinataireResponse.model_validate(destinataire)

    @staticmethod
    def update_entity(
        destinataire: Destinataire, data: DestinataireUpdate
    ) -> Destinataire:
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(destinataire, key, value)
        return destinataire
