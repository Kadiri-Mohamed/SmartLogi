from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.modules.colis.enums import Priorite, Statut


Poids = Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2)]


class ColisCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str = Field(min_length=1)
    poids: Poids
    priorite: Priorite = Priorite.NORMALE
    ville_destination: str = Field(min_length=1, max_length=100)
    id_client_expediteur: int
    id_destinataire: int
    id_zone: int


class ColisUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str | None = Field(default=None, min_length=1)
    poids: Poids | None = None
    priorite: Priorite | None = None
    ville_destination: str | None = Field(default=None, min_length=1, max_length=100)
    id_client_expediteur: int | None = None
    id_destinataire: int | None = None
    id_zone: int | None = None


class ColisResponse(ColisCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    numero_suivi: str
    statut: Statut
    date_creation: datetime
    chemin_preuve_livraison: str | None
    id_livreur: int | None


class ColisFilters(BaseModel):
    q: str | None = None
    statut: Statut | None = None
    priorite: Priorite | None = None
    id_zone: int | None = None
    id_livreur: int | None = None
    ville_destination: str | None = None


class ColisAffectation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id_livreur: int | None = Field(description="Utiliser null pour annuler l'affectation")


class ColisStatutUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id_livreur: int
    statut: Statut


class HistoriqueResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    id_colis: int
    statut: Statut
    date_changement: datetime
    commentaire: str | None
