from app.modules.clients.models import ClientExpediteur
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate


class ClientMapper:

    @staticmethod
    def to_entity(data: ClientCreate) -> ClientExpediteur:
        return ClientExpediteur(**data.model_dump())

    @staticmethod
    def to_response(client: ClientExpediteur) -> ClientResponse:
        return ClientResponse.model_validate(client)

    @staticmethod
    def update_entity(client: ClientExpediteur, data: ClientUpdate) -> ClientExpediteur:
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(client, key, value)
        return client
