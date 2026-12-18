from app.core.exceptions import ConflictException, NotFoundException


class DestinataireNotFoundException(NotFoundException):

    def __init__(self):
        super().__init__("Destinataire introuvable")


class DestinataireInUseException(ConflictException):

    def __init__(self):
        super().__init__("Impossible de supprimer un destinataire associé à des colis")
