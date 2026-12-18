from app.core.exceptions import (
    BusinessRuleException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
)


class ColisNotFoundException(NotFoundException):

    def __init__(self):
        super().__init__("Colis introuvable")


class ColisConflictException(ConflictException):

    def __init__(self):
        super().__init__("Conflit lors de l'enregistrement du colis")


class AffectationException(BusinessRuleException):
    pass


class LivreurNonAffecteException(ForbiddenException):

    def __init__(self):
        super().__init__("Seul le livreur affecté peut modifier le statut du colis")


class TransitionException(BusinessRuleException):
    pass


class PreuveLivraisonException(BusinessRuleException):
    pass


class ColisModificationException(BusinessRuleException):
    pass
