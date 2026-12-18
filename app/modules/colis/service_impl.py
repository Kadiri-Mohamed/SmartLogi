import logging
import warnings
from io import BytesIO
from pathlib import Path
from typing import BinaryIO
from uuid import uuid4

from PIL import Image
from pypdf import PdfReader
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.pagination import PageResponse, paginate, validate_pagination
from app.modules.clients.exceptions import ClientNotFoundException
from app.modules.clients.repository import ClientRepository
from app.modules.colis.enums import Statut
from app.modules.colis.exceptions import (
    AffectationException,
    ColisConflictException,
    ColisModificationException,
    ColisNotFoundException,
    LivreurNonAffecteException,
    PreuveLivraisonException,
    TransitionException,
)
from app.modules.colis.mapper import ColisMapper
from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import (
    ColisAffectation,
    ColisCreate,
    ColisFilters,
    ColisResponse,
    ColisStatutUpdate,
    ColisUpdate,
    HistoriqueResponse,
)
from app.modules.colis.service import ColisService
from app.modules.destinataires.exceptions import DestinataireNotFoundException
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.livreurs.exceptions import LivreurNotFoundException
from app.modules.livreurs.repository import LivreurRepository
from app.modules.zones.exceptions import ZoneNotFoundException
from app.modules.zones.repository import ZoneRepository


logger = logging.getLogger(__name__)


class ColisServiceImpl(ColisService):

    PROOF_DIR = Path("uploads/preuves")
    MAX_PROOF_SIZE = 5 * 1024 * 1024
    PROOF_TYPES = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "application/pdf": ".pdf",
    }

    NEXT_STATUS = {
        Statut.CREE: Statut.COLLECTE,
        Statut.COLLECTE: Statut.EN_STOCK,
        Statut.EN_STOCK: Statut.EN_TRANSIT,
        Statut.EN_TRANSIT: Statut.LIVRE,
    }

    def __init__(
        self,
        repository: ColisRepository,
        client_repository: ClientRepository,
        destinataire_repository: DestinataireRepository,
        zone_repository: ZoneRepository,
        livreur_repository: LivreurRepository,
        db: Session
    ):
        self.repository = repository
        self.client_repository = client_repository
        self.destinataire_repository = destinataire_repository
        self.zone_repository = zone_repository
        self.livreur_repository = livreur_repository
        self.db = db

    def _get_colis(self, id: int, *, for_update: bool = False) -> Colis:
        colis = self.repository.find_by_id(id, for_update=for_update)
        if colis is None:
            raise ColisNotFoundException()
        return colis

    def _check_references(self, data: ColisCreate | ColisUpdate) -> None:
        if data.id_client_expediteur is not None:
            if self.client_repository.find_by_id(data.id_client_expediteur) is None:
                raise ClientNotFoundException()
        if data.id_destinataire is not None:
            if self.destinataire_repository.find_by_id(data.id_destinataire) is None:
                raise DestinataireNotFoundException()
        if data.id_zone is not None:
            if self.zone_repository.find_by_id(data.id_zone) is None:
                raise ZoneNotFoundException()

    def _save(self, colis: Colis, commentaire: str | None = None) -> ColisResponse:
        try:
            self.repository.save(colis)
            if commentaire is not None:
                historique = HistoriqueLivraison(
                    id_colis=colis.id,
                    statut=colis.statut,
                    commentaire=commentaire,
                )
                self.repository.save_history(historique)

            response = ColisMapper.to_response(colis)
            self.db.commit()
            return response
        except IntegrityError as exc:
            self.db.rollback()
            raise ColisConflictException() from exc
        except Exception:
            self.db.rollback()
            raise

    def create(self, data: ColisCreate) -> ColisResponse:
        self._check_references(data)
        numero_suivi = uuid4().hex.upper()
        colis = ColisMapper.to_entity(data, numero_suivi)
        return self._save(colis, "Création du colis")

    def get_by_id(self, id: int) -> ColisResponse:
        return ColisMapper.to_response(self._get_colis(id))

    def get_by_numero_suivi(self, numero_suivi: str) -> ColisResponse:
        colis = self.repository.find_by_numero_suivi(numero_suivi)
        if colis is None:
            raise ColisNotFoundException()
        return ColisMapper.to_response(colis)

    def get_all(
        self,
        filters: ColisFilters,
        page: int = 1,
        size: int = 10,
        sort: str = "id"
    ) -> PageResponse[ColisResponse]:
        validate_pagination(page, size, sort, self.repository.SORT_FIELDS)
        colis, total = self.repository.find_all(page, size, sort, **filters.model_dump())
        items = [ColisMapper.to_response(item) for item in colis]
        return paginate(items, total, page, size)

    def assign_livreur(self, id: int, data: ColisAffectation) -> ColisResponse:
        colis = self._get_colis(id, for_update=True)
        if colis.statut not in (Statut.CREE, Statut.COLLECTE, Statut.EN_STOCK):
            raise AffectationException("Affectation interdite après la mise en transit")

        if data.id_livreur is not None:
            livreur = self.livreur_repository.find_by_id(data.id_livreur, for_update=True)
            if livreur is None:
                raise LivreurNotFoundException()
            if livreur.id_zone != colis.id_zone:
                raise AffectationException("Le livreur doit appartenir à la zone du colis")
            commentaire = f"Affectation au livreur {livreur.id}"
        else:
            commentaire = f"Annulation de l'affectation du livreur {colis.id_livreur}"

        if data.id_livreur == colis.id_livreur:
            return ColisMapper.to_response(colis)

        colis.id_livreur = data.id_livreur
        return self._save(colis, commentaire)

    def update_status(self, id: int, data: ColisStatutUpdate) -> ColisResponse:
        colis = self._get_colis(id, for_update=True)
        if colis.id_livreur != data.id_livreur:
            raise LivreurNonAffecteException()
        if self.NEXT_STATUS.get(colis.statut) != data.statut:
            raise TransitionException(
                f"Transition interdite de {colis.statut.value} vers {data.statut.value}"
            )
        if data.statut == Statut.LIVRE and (
            not colis.chemin_preuve_livraison
            or not Path(colis.chemin_preuve_livraison).is_file()
        ):
            raise TransitionException("Une preuve de livraison est obligatoire")

        colis.statut = data.statut
        return self._save(colis, f"Changement de statut par le livreur {data.id_livreur}")

    def get_history(self, id: int) -> list[HistoriqueResponse]:
        self._get_colis(id)
        return [
            ColisMapper.to_history_response(event)
            for event in self.repository.find_history(id)
        ]

    def _validate_proof(self, content: bytes, content_type: str | None) -> str:
        if content_type is None or content_type not in self.PROOF_TYPES:
            raise PreuveLivraisonException("Utiliser un fichier JPEG, PNG ou PDF")
        if not content or len(content) > self.MAX_PROOF_SIZE:
            raise PreuveLivraisonException("Fichier vide ou supérieur à 5 Mo")

        try:
            if content_type == "application/pdf":
                reader = PdfReader(BytesIO(content), strict=True)
                if not reader.pages:
                    raise ValueError("PDF sans page")
            else:
                image_format = "JPEG" if content_type == "image/jpeg" else "PNG"
                with warnings.catch_warnings():
                    warnings.simplefilter("error", Image.DecompressionBombWarning)
                    with Image.open(BytesIO(content), formats=[image_format]) as image:
                        image.verify()
                    # verify() contrôle la structure, load() décode les pixels.
                    with Image.open(BytesIO(content), formats=[image_format]) as image:
                        image.load()
        except Exception as exc:
            raise PreuveLivraisonException(
                "Fichier illisible ou contenu incompatible avec le type déclaré"
            ) from exc

        return self.PROOF_TYPES[content_type]

    def _remove_proof(self, path: Path) -> None:
        if path.parent != self.PROOF_DIR:
            return
        try:
            path.unlink(missing_ok=True)
        except OSError:
            logger.exception("Impossible de nettoyer une preuve de livraison")

    def upload_proof(
        self, id: int, file: BinaryIO, content_type: str | None
    ) -> ColisResponse:
        colis = self._get_colis(id, for_update=True)
        if colis.statut != Statut.EN_TRANSIT:
            raise PreuveLivraisonException("Le colis doit être en transit")

        content = file.read(self.MAX_PROOF_SIZE + 1)
        extension = self._validate_proof(content, content_type)
        previous = colis.chemin_preuve_livraison
        self.PROOF_DIR.mkdir(parents=True, exist_ok=True)
        path = self.PROOF_DIR / f"{uuid4().hex}{extension}"

        # Conserver l'ancienne preuve jusqu'à la validation de la transaction.
        output = path.open("xb")
        try:
            with output:
                output.write(content)
            colis.chemin_preuve_livraison = path.as_posix()
            response = self._save(colis)
        except Exception:
            self._remove_proof(path)
            raise

        if previous:
            self._remove_proof(Path(previous))
        return response

    def update(self, id: int, data: ColisUpdate) -> ColisResponse:
        colis = self._get_colis(id, for_update=True)
        updates = data.model_dump(exclude_unset=True)
        if any(value is None for value in updates.values()):
            raise ColisModificationException("Les champs ne peuvent pas être null")
        if colis.statut == Statut.LIVRE:
            raise ColisModificationException("Un colis livré ne peut plus être modifié")
        if colis.statut != Statut.CREE and updates.keys() - {"priorite"}:
            raise ColisModificationException("Seule la priorité peut encore être modifiée")

        self._check_references(data)
        commentaire = None
        if data.id_zone is not None and data.id_zone != colis.id_zone:
            if colis.id_livreur is not None:
                commentaire = (
                    f"Annulation de l'affectation du livreur {colis.id_livreur} "
                    "après changement de zone"
                )
                colis.id_livreur = None

        ColisMapper.update_entity(colis, data)
        return self._save(colis, commentaire)

    def delete(self, id: int) -> None:
        colis = self._get_colis(id, for_update=True)
        if colis.statut != Statut.CREE:
            raise ColisModificationException(
                "Seul un colis au statut CREE peut être supprimé"
            )
        try:
            self.repository.delete(colis)
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ColisConflictException() from exc
        except Exception:
            self.db.rollback()
            raise
