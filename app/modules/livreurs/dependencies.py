from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.service import LivreurService
from app.modules.livreurs.service_impl import LivreurServiceImpl
from app.modules.zones.repository import ZoneRepository


def get_livreur_service(db: Session = Depends(get_db)) -> LivreurService:
    return LivreurServiceImpl(LivreurRepository(db), ZoneRepository(db), db)
