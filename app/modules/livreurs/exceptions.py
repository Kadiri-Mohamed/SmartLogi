from app.core.exceptions import ConflictException, NotFoundException


class LivreurNotFoundException(NotFoundException):

    def __init__(self):
        super().__init__("Livreur introuvable")


class LivreurInUseException(ConflictException):

    def __init__(self):
        super().__init__("Impossible de supprimer un livreur associé à des colis")


class LivreurZoneConflictException(ConflictException):

    def __init__(self):
        super().__init__("Ce livreur a encore des colis à livrer dans sa zone")
