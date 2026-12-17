
from app.core.exceptions import (
    NotFoundException,
    ConflictException
)


class ZoneNotFoundException(NotFoundException):

    def __init__(self):
        super().__init__("Zone introuvable")


class ZoneAlreadyExistsException(ConflictException):

    def __init__(self):
        super().__init__("Code postal déjà utilisé")


class ZoneInUseException(ConflictException):

    def __init__(self):
        super().__init__(
            "Impossible de supprimer une zone "
            "associée à des livreurs ou des colis"
        )
