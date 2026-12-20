# SmartLogi SDMS

**Smart Delivery Management System** — API REST de gestion des colis et des livraisons.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.x-red)

## Présentation

SmartLogi SDMS est une application backend destinée à la gestion des opérations de livraison au Maroc. Elle centralise les zones géographiques, les clients expéditeurs, les destinataires, les livreurs et les colis, tout en assurant la traçabilité du cycle de livraison.

Le projet adopte une architecture modulaire en couches afin de séparer les responsabilités et de faciliter la maintenance et les tests. Le périmètre ne comprend pas de système d'authentification.

## Fonctionnalités prévues

- Gestion CRUD des zones, clients expéditeurs, destinataires et livreurs.
- Création des colis et génération d'un numéro de suivi unique.
- Affectation des livreurs selon leur zone géographique.
- Gestion des transitions de statut et historique des livraisons.
- Téléversement des preuves de livraison (JPEG, PNG, PDF).
- Recherche, filtres, pagination commune et tri dynamique.
- Gestion centralisée des erreurs et documentation Swagger.

## Technologies

| Technologie | Rôle |
|---|---|
| Python | Langage de développement |
| FastAPI | API REST |
| SQLAlchemy 2 | ORM et transactions |
| PostgreSQL | Base de données relationnelle |
| Psycopg 3 | Driver PostgreSQL |
| Pydantic 2 | Validation et sérialisation |
| Pydantic Settings | Configuration de l'application |
| Alembic | Migrations de la base de données |
| Uvicorn | Serveur ASGI |
| Git / GitHub | Gestion des versions |
| Jira | Gestion des tâches |

## Architecture

```text
SmartLogi/
├── alembic/
│   ├── versions/
│   └── env.py
├── app/
│   ├── main.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── exceptions.py
│   │   ├── exception_handlers.py
│   │   ├── logging.py
│   │   └── pagination.py
│   └── modules/
│       ├── zones/
│       ├── clients/
│       ├── destinataires/
│       ├── livreurs/
│       └── colis/
├── alembic.ini
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

Chaque module suit la structure de référence du module Zone :

| Fichier | Responsabilité |
|---|---|
| `models.py` | Entités SQLAlchemy et relations |
| `schemas.py` | Schémas Pydantic |
| `mapper.py` | Conversion entre entités et schémas |
| `repository.py` | Accès aux données |
| `service.py` | Contrat abstrait du service |
| `service_impl.py` | Règles métier et transactions |
| `exceptions.py` | Exceptions spécifiques au module |
| `dependencies.py` | Injection des dépendances |
| `router.py` | Endpoints HTTP |

```mermaid
flowchart TD
    A[Client / Swagger] --> B[Router]
    D[Dependencies] -.-> B
    B --> C[ServiceImpl]
    C -. implements .-> S[Service]
    C --> R[Repository]
    R --> DB[(PostgreSQL)]
    C --> M[Mapper]
    M --> P[Schemas]
    C --> E[Exceptions]
    E --> H[Exception handlers]
```

Les repositories exécutent les requêtes et utilisent `flush()`. Les services contrôlent les transactions avec `commit()` et `rollback()`.

## Installation

### Prérequis

- Python 3.10 ou supérieur
- PostgreSQL démarré localement
- Git

### 1. Préparer le projet

Cloner le dépôt depuis GitHub, puis ouvrir son dossier dans un terminal.

```cmd
cd SmartLogi
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Sous Linux/macOS, activer l'environnement avec `source .venv/bin/activate`.

### 2. Configurer PostgreSQL

Créer la base de données depuis pgAdmin ou psql :

```sql
CREATE DATABASE smartlogi;
```

Copier le fichier de configuration sous Windows CMD :

```cmd
copy .env.example .env
```

Adapter les variables du fichier `.env` :

```dotenv
APP_NAME="SmartLogi SDMS"
DEBUG=false
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/smartlogi
```

Remplacer `YOUR_PASSWORD` par le mot de passe PostgreSQL local (encoder les caractères spéciaux de l'URL si nécessaire). Ne jamais publier le fichier `.env` ni les identifiants réels.

### 3. Appliquer les migrations

```cmd
alembic upgrade head
alembic current
```

Pour une future modification des modèles :

```cmd
alembic revision --autogenerate -m "description de la modification"
alembic upgrade head
```

Relire toute migration générée avant de l'appliquer.

### 4. Démarrer l'application

```cmd
uvicorn app.main:app --reload
```

| Ressource | URL |
|---|---|
| API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| OpenAPI | http://localhost:8000/openapi.json |

## Modèle de données

```mermaid
erDiagram
    ZONE ||--o{ LIVREUR : contient
    ZONE ||--o{ COLIS : destination
    CLIENT_EXPEDITEUR ||--o{ COLIS : expedie
    DESTINATAIRE ||--o{ COLIS : recoit
    LIVREUR o|--o{ COLIS : livre
    COLIS ||--o{ HISTORIQUE_LIVRAISON : possede
```

| Entité | Description |
|---|---|
| Zone | Nom et code postal unique |
| ClientExpediteur | Coordonnées de l'expéditeur, email unique |
| Destinataire | Coordonnées du destinataire |
| Livreur | Coordonnées, véhicule et zone |
| Colis | Suivi, poids, priorité, statut et associations |
| HistoriqueLivraison | Statuts, dates et commentaires de suivi |

## API REST

### Ressources de référence

Les routes CRUD suivent la même convention pour `/zones`, `/clients`, `/destinataires` et `/livreurs`.

| Méthode | Route | Description |
|---|---|---|
| POST | `/{ressource}` | Créer |
| GET | `/{ressource}` | Lister avec pagination |
| GET | `/{ressource}/{id}` | Consulter |
| PATCH | `/{ressource}/{id}` | Modifier partiellement |
| DELETE | `/{ressource}/{id}` | Supprimer |

### Colis et suivi

Le module Colis couvre la création, la consultation, la modification, la suppression, l'affectation d'un livreur, les transitions de statut, le suivi par numéro, l'historique et la preuve de livraison. Consulter Swagger pour les chemins et paramètres effectivement exposés par l'implémentation.

### Exemple : créer une zone

`POST /zones`

```json
{
  "nom": "Tanger",
  "code_postal": "90000"
}
```

Réponse attendue : `201 Created`.

```json
{
  "id": 1,
  "nom": "Tanger",
  "code_postal": "90000"
}
```

### Pagination, recherche et tri

```http
GET /zones?page=1&size=10&q=tanger&sort=-nom
```

| Paramètre | Description | Défaut |
|---|---|---|
| `page` | Numéro de page (minimum 1) | 1 |
| `size` | Taille de page (1 à 100) | 10 |
| `q` | Recherche par mot-clé | Aucun |
| `sort` | Champ autorisé, préfixe `-` pour décroissant | id |

```json
{
  "items": [{"id": 1, "nom": "Tanger", "code_postal": "90000"}],
  "total": 1,
  "page": 1,
  "size": 10,
  "pages": 1
}
```

La pagination SQL utilise `LIMIT` et `OFFSET`. Le total est calculé après filtrage et avant pagination. Les composants `PageResponse`, `PaginationParams` et `paginate()` sont centralisés dans `core/pagination.py`.

## Règles métier

### Cycle de livraison

```mermaid
stateDiagram-v2
    [*] --> CREE
    CREE --> COLLECTE
    COLLECTE --> EN_STOCK
    EN_STOCK --> EN_TRANSIT
    EN_TRANSIT --> LIVRE
    LIVRE --> [*]
```

- Aucun saut de statut ni retour en arrière.
- Le colis est créé avec le statut `CREE` et la priorité `NORMALE` par défaut.
- Priorités disponibles : `BASSE`, `NORMALE`, `HAUTE`.
- Le poids est strictement positif, avec deux décimales maximum.
- L'affectation est autorisée pour les statuts `CREE`, `COLLECTE` et `EN_STOCK`, avec un livreur de la même zone.
- Seul le livreur affecté peut effectuer les transitions de livraison. Sans authentification, cette vérification métier ne constitue pas une garantie d'identité.
- La preuve de livraison est acceptée uniquement en `EN_TRANSIT`, au format JPEG, PNG ou PDF, avec une limite de 5 Mo. Elle est obligatoire avant `LIVRE`.
- Les données du colis sont modifiables uniquement en `CREE`, sauf la priorité qui reste modifiable jusqu'à la livraison.
- Un changement de zone annule l'affectation du livreur et génère un historique.
- La création, les affectations, leurs annulations et les transitions sont historisées dans la même transaction que le colis.
- Seuls les colis `CREE` peuvent être supprimés, avec leur historique.
- Les ressources de référence associées à des colis ne peuvent pas être supprimées ; une zone associée à un livreur ne peut pas non plus être supprimée.
- Un livreur ne peut changer de zone tant qu'il possède des colis non livrés.

## Gestion des erreurs

| Code HTTP | Signification |
|---|---|
| 200 | Consultation ou modification réussie |
| 201 | Création réussie |
| 204 | Suppression réussie |
| 403 | Opération interdite |
| 404 | Ressource introuvable |
| 409 | Conflit, doublon ou ressource utilisée |
| 422 | Validation ou règle métier non respectée |
| 500 | Erreur interne |

Exemple de réponse :

```json
{
  "code": "NOT_FOUND",
  "message": "Zone introuvable",
  "status": 404
}
```

## Vérification et tests

```cmd
python -c "import app.modules; from sqlalchemy.orm import configure_mappers; configure_mappers(); print('ORM OK')"
python -c "from app.main import app; print('Application OK')"
alembic current
```

Utiliser Swagger pour vérifier les CRUD, les doublons, les ressources inexistantes, la pagination, les filtres, les transitions invalides et les preuves de livraison. Effectuer les tests destructifs sur une base isolée.

## État du projet

L'architecture ci-dessus décrit le périmètre cible. La disponibilité effective des fonctionnalités et des routes doit être vérifiée dans Swagger et dans le code du dépôt. Les résultats des tests ne sont pas certifiés par ce document.

## Auteur

**Mohamed Kadiri** — Développeur Full Stack, YouCode.
