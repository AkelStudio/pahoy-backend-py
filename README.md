# PaHoy Backend

PaHoy is a Django REST API for a location-aware freelancing platform. Clients discover nearby Talents, Skills, and Gigs; authenticated users can manage profiles and marketplace activity through session or token authentication.

> **Documentation source of truth:** the routed URL configuration, views, serializers, and models. The complete frontend contract is in [`api-spec.json`](api-spec.json).

## Current implementation

The backend currently exposes **41 paths and 42 API operations** across eight API groups:

| Group | Prefix | Operations | State |
|---|---|---:|---|
| Authentication | `/api/auth/` | 11 | Implemented |
| Profiles | `/api/profile/` | 2 | Implemented |
| Skills | `/api/skills/` | 7 | Implemented |
| Gigs | `/api/gigs/` | 7 | Implemented |
| Contracts | `/api/contracts/` | 6 | Implemented |
| Reviews | `/api/reviews/` | 4 | Implemented with creation route disabled |
| Talents | `/api/talents/` | 1 | Implemented search |
| Chat | `/api/chat/` | 4 | Room creation and REST message sync implemented |

Models also exist for Blog, KYC, and other planned domains, but those apps do not currently expose public API routes.

## Platform flow

```text
Register
   │
   ▼
User ──signals──> Profile ──signals──> ClientProfile + TalentProfile
   │                                      │
   ├── authenticate (session or token)    ├── Talent: skills and gigs
   └── set location and profile           └── Client: discover and contract
                                             │
                                             ▼
                              Contract Proposal (Propuesta)
                                             │
                                             ▼
                              Accept → Active → Concluded
                                             │
                              Review record + messaging data
```

A registered account receives both a `Profile`, a `ClientProfile`, and a `TalentProfile` through signal handlers. The product can therefore support both roles from one account; the current API does not expose a separate role-selection endpoint.

## Technology stack

- Python 3.12.3
- Django 6.0
- Django REST Framework
- PostgreSQL with PostGIS
- Session authentication for web/admin clients
- DRF token authentication for mobile and SPA clients
- AWS S3 / `django-storages` configuration for media storage
- AWS Elastic Beanstalk deployment configuration

## Authentication

Protected API endpoints require token authentication.

### Registration and token authentication

1. `POST /api/auth/register/` with a username containing no whitespace, email, password, and password confirmation — returns user data plus an authentication token.
2. Send `Authorization: Token <token>` with protected requests.
3. Alternatively, `POST /api/auth/token/obtain/` with email and password returns user data plus a token.
4. `POST /api/auth/token/refresh/` with the current token to rotate it.
5. `POST /api/auth/token/logout/` with the token in the JSON body to delete it.

### Login and token authentication

1. `POST /api/auth/login/` with email and password — returns user data plus a token and establishes a session cookie.
2. Send `Authorization: Token <token>` with protected requests. The session cookie alone is not accepted by the current DRF API configuration.
3. `POST /api/auth/logout/` to end the session and optionally delete the token.

## API endpoints

All routes below are relative to the `/api/` prefix and require authentication unless marked **Public**.

### Authentication — `/api/auth/`

| Method | Route | Purpose |
|---|---|---|
| POST | `/register/` | Register a user — **Public** |
| POST | `/login/` | Create a session and return user/token — **Public** |
| POST | `/logout/` | End session and optionally delete token |
| GET | `/user/` | Get authenticated user |
| POST | `/change-email/` | Change email after password verification |
| POST | `/change-password/` | Change password after current-password verification |
| POST | `/delete-account/` | Delete account after password verification |
| PATCH | `/update-location/` | Store latitude/longitude on the User |
| POST | `/token/obtain/` | Obtain token — **Public** |
| POST | `/token/refresh/` | Rotate token — **Public** |
| POST | `/token/logout/` | Delete token — **Public route** |

### Profiles — `/api/profile/`

| Method | Route | Purpose |
|---|---|---|
| GET | `/retrieve/` | Retrieve authenticated Profile, including the user's total `gig_count` |
| PATCH | `/update/` | Partially update profile and optional image; response includes `gig_count` |

### Skills — `/api/skills/`

| Method | Route | Purpose |
|---|---|---|
| GET | `/search/` | Search by location, text, and proficiency |
| GET | `/list/?talent=<uuid>` | List skills for a talent |
| GET | `/retrieve/<uuid:skill_id>` | Retrieve a skill; this route currently has no trailing slash |
| POST | `/create/` | Create a skill for the authenticated TalentProfile |
| PATCH | `/update/<uuid:skill_id>/` | Update an owned skill |
| DELETE | `/delete/<uuid:skill_id>/` | Delete an owned skill |
| GET | `/my-skills/` | List the authenticated user's skills |

### Gigs — `/api/gigs/`

| Method | Route | Purpose |
|---|---|---|
| GET | `/list/?talent=<uuid>` | List gigs for an owned talent profile |
| GET | `/retrieve/<uuid:gig_id>/` | Retrieve a gig with talent profile details and user location |
| POST | `/create/` | Create a gig for the authenticated TalentProfile |
| PATCH | `/update/<uuid:gig_id>/` | Update an owned gig |
| DELETE | `/delete/<uuid:gig_id>/` | Delete an owned gig |
| GET | `/search/` | Search active gigs by location and text |
| GET | `/my-gigs/` | List own gigs; optional `is_active=true|false` |

Gig create/update serializers currently expose `name`, `description`, `images_uris`, `price`, `is_active`, and `tags`. The model fields `gig_front_img` and `price_type` are not exposed by those serializers yet. The single-gig retrieve response additionally includes `talent_info` with the talent's `first_name`, `last_name`, `bio`, `profile_pic`, and user `location`. Location coordinates use GeoJSON `[longitude, latitude]` order, and profile fields may be null.

### Contracts — `/api/contracts/`

| Method | Route | Purpose |
|---|---|---|
| GET | `/list/` | List contracts involving the authenticated user, with filters |
| GET | `/retrieve/<uuid:contract_id>/` | Retrieve a contract |
| POST | `/create/` | Create a `Propuesta`; price fields default from the Gig |
| PATCH | `/update/<uuid:contract_id>/` | Update status or price fields |
| DELETE | `/delete/<uuid:contract_id>/` | Delete a contract |
| PATCH | `/accept/<uuid:contract_id>/` | Assign current user as client and change `Propuesta` to `Activo` |

Contract statuses are `Propuesta`, `Activo`, `Concluido`, `Confirmado`, `Disputa`, and `Cancelado`. Price types are `Fijo` and `Horas`.

**Access control:** A user can list, retrieve, or delete a contract if they satisfy any of the following conditions:
- They are the assigned **client** on the contract (`contract.client.profile.user`).
- They are the **gig talent** who owns the gig linked to the contract (`contract.gig.talent.profile.user`).
- They are a **participant** in a ChatRoom associated with the contract's gig (`contract.gig.chat_rooms.participants`).

This allows both the talent and the prospective client to view a contract proposal before the client formally accepts it.

### Reviews — `/api/reviews/`

| Method | Route | Purpose |
|---|---|---|
| GET | `/list/?gig=<uuid>` | List review records for a Gig |
| GET | `/retrieve/<uuid:review_id>/` | Retrieve a review |
| PATCH | `/update/<uuid:review_id>/` | Update the caller's client or Talent review fields |
| GET | `/my-reviews/` | List involved reviews with optional filters |

`ReviewCreateView` exists in code but `/create/` is currently commented out of `reviews/urls.py`. A review record is created by the active contract post-save signal, subject to the current contract lifecycle implementation.

### Talents — `/api/talents/`

| Method | Route | Purpose |
|---|---|---|
| GET | `/search/` | Search non-anonymous TalentProfiles by location, ordered by distance |

### Chat — `/api/chat/`

| Method | Route | Purpose |
|---|---|---|
| GET | `/rooms/` | List rooms containing the authenticated User |
| POST | `/rooms/create/` | Create or retrieve the single room for a Gig and client pair; new rooms contain the requester and Gig owner |
| GET | `/rooms/<uuid:room_id>/messages/?page=<number>` | Retrieve paginated messages, newest first; use `next`/`previous` for history |
| POST | `/rooms/<uuid:room_id>/messages/` | Send a message with optional attachment and Contract association |

The current chat implementation is REST-based room and message synchronization. WebSocket integration is not active and the old consumer is not present. Authenticated users can create or retrieve one ChatRoom per Gig and client pair; the requester is stored in `client_user` and new rooms contain the requester plus the Gig owner's User in `participants`. Repeating the request for the same pair returns the existing room with `200` and preserves its name and UUID. A talent cannot create a room for their own Gig. Message retrieval is page-number paginated with a default page size of 20, ordered newest first, and restricted to room participants. Message creation derives the room and sender server-side, accepts optional attachments and Contracts, and rejects Contracts that do not belong to the room's Gig. Message senders are linked directly to User records, and each Message may optionally reference a Contract; deleting that Contract sets the message relation to null. Deleting a User anonymizes the related Profile and reassigns that user's Messages to the same anonymous replacement User.

## Geolocation behavior

Skills, gigs, and talents use the authenticated user's `User.location` unless both `latitude` and `longitude` are supplied. The supplied coordinates override the stored location. The current view default for `distance` is 5 km. Talent search excludes every `TalentProfile` associated with a user whose `is_anonymous` flag is true, including profiles retained after account deletion.

Search implementation uses PostGIS `Point`, `dwithin`, and `Distance`; results are ordered by calculated distance where the view annotates it.

```python
from django.contrib.gis.geos import Point
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.measure import D

point = Point(longitude, latitude, srid=4326)
gigs = Gig.objects.filter(
    talent__profile__user__location__dwithin=(point, D(km=5))
).annotate(
    distance=Distance("talent__profile__user__location", point)
).order_by("distance")
```

## Domain models

| Model | Current role |
|---|---|
| `User` | UUID account, credentials, location, activation state |
| `Profile` | Personal details, profile image, KYC flags |
| `ClientProfile` | Client role linked one-to-one to Profile |
| `TalentProfile` | Talent role linked one-to-one to Profile |
| `Skill` | Talent capability with proficiency and experience choices |
| `Gig` | Talent offering with price, images/tags, and active state |
| `Contract` | Gig proposal and lifecycle record |
| `ContractCrossReview` | Client/Talent review fields for a contract |
| `ChatRoom` | User participants, creator user, and optional Gig association |
| `Message` | Room message, User sender, optional Contract, content, and optional attachment |
| `Kyc` | KYC document storage model; no public route yet |
| `Category`, `Post` | Blog models; no public route yet |

All application primary keys use UUIDs where implemented. User location uses WGS84 (`SRID 4326`) PostGIS points; GeoJSON coordinates use `[longitude, latitude]` ordering.

## Setup

### Prerequisites

- Python 3.12.3
- PostgreSQL with the PostGIS extension
- `createdb`, GDAL, and the platform's required system libraries

### Environment variables

The application requires certain environment variables to run. Copy `.env.example` to `.env` and fill in the values:

```bash
cp .env.example .env
```

#### Required (all environments)

| Variable | Description |
|----------|-------------|
| `DJANGO_SECRET_KEY` | Django secret key for cryptographic signing. Generate one with `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"` |

#### Development (local `.env`)

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_NAME` | `pahoy_dev` | PostgreSQL database name |
| `DB_USER` | `postgres` | Database user |
| `DB_PASSWORD` | _(empty)_ | Database password |
| `DB_HOST` | `localhost` | Database host |
| `DB_PORT` | `5432` | Database port |

#### Production (Elastic Beanstalk environment properties)

| Variable | Description |
|----------|-------------|
| `DJANGO_SECRET_KEY` | Django secret key (use a strong, unique value) |
| `AWS_STORAGE_BUCKET_NAME` | S3 bucket name for media and static files |
| `AWS_S3_CUSTOM_DOMAIN` | _(optional)_ Custom S3 domain; auto-generated from bucket name if omitted |
| `AWS_DB_SECRET_NAME` | _(optional, default: `PaHoyDbCredentials`)_ AWS Secrets Manager secret name for DB credentials |
| `AWS_REGION` | _(optional, default: `us-east-1`)_ AWS region |

### Installation

```bash
git clone <repository-url>
cd pahoy-backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Configure the required environment variables in `.env`, then create and migrate the database:

```bash
createdb pahoy
cd pahoy
python manage.py migrate
python manage.py createsuperuser
```

Run the development server from `pahoy-backend/pahoy/`:

```bash
source ../.venv/bin/activate
python manage.py runserver
```

The Django admin is available at `/admin/`.

## Common commands

Run commands from `pahoy-backend/pahoy/` with `.venv` activated:

```bash
python manage.py check
python manage.py test
python manage.py migrate
python manage.py makemigrations
python manage.py runserver
```

## Project structure

```text
pahoy-backend/
├── pahoy/
│   ├── accounts/       # User authentication and token/session flows
│   ├── profiles/       # Profile retrieval and updates
│   ├── skills/         # Talent skills and geospatial search
│   ├── gigs/           # Talent gigs and geospatial search
│   ├── contracts/      # Proposal and contract lifecycle
│   ├── reviews/        # Contract review retrieval and updates
│   ├── talents/        # Talent geospatial search
│   ├── chat/           # Chat rooms and REST message synchronization
│   ├── clients/        # ClientProfile model and signal support
│   ├── kyc/            # KYC model, currently without public routes
│   ├── blog/           # Blog models, currently without public routes
│   └── pahoy/          # Settings, URL routing, ASGI, and WSGI
├── .ebextensions/      # Elastic Beanstalk configuration
├── .github/workflows/  # Deployment workflow
├── .env                # Local environment configuration
├── requirements.txt
└── README.md
```

## Current limitations and next work

- Add and route a KYC API with permissions and verification workflow.
- Add public Blog, Knowledge, and Support APIs.
- Implement Billing and Payment domains.
- Enable WebSocket chat after authentication and room-membership rules are defined.
- Validate that an optional Message Contract belongs to the room's Gig and enforce production rate limits for message creation.
- Re-enable and validate the review creation route after the contract/review lifecycle is finalized.

## Documentation and conventions

- OpenAPI contract: [`api-spec.json`](api-spec.json).
- Commit messages follow Angular Conventional Commits, for example `feat(chat): add room membership checks`.
- Do not commit secrets or private deployment keys. All sensitive values must be provided via environment variables.

## License

MIT
