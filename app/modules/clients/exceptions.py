from app.core.exceptions import ConflictException, NotFoundException


class ClientNotFoundException(NotFoundException):

    def __init__(self):
        super().__init__("Client expéditeur introuvable")


class ClientAlreadyExistsException(ConflictException):

    def __init__(self):
        super().__init__("Adresse email déjà utilisée")


class ClientInUseException(ConflictException):

    def __init__(self):
        super().__init__("Impossible de supprimer un client associé à des colis")
