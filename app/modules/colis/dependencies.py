from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.clients.repository import ClientRepository
from app.modules.colis.repository import ColisRepository
from app.modules.colis.service import ColisService
from app.modules.colis.service_impl import ColisServiceImpl
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.livreurs.repository import LivreurRepository
from app.modules.zones.repository import ZoneRepository


def get_colis_service(db: Session = Depends(get_db)) -> ColisService:
    return ColisServiceImpl(
        repository=ColisRepository(db),
        client_repository=ClientRepository(db),
        destinataire_repository=DestinataireRepository(db),
        zone_repository=ZoneRepository(db),
        livreur_repository=LivreurRepository(db),
        db=db,
    )
