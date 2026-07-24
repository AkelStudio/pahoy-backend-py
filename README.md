# PaHoy - Backend

A freelancing platform backend built with Django 6.0 that connects nearby clients with freelancers (Talents) through geolocation-based gig discovery.

## Features

### Authentication & User Management
- Custom user model with UUID primary keys
- **Session-based authentication** (primary for web/admin)
- **Token-based authentication** (for mobile apps/SPAs)
- User registration with validation (password strength, username/email uniqueness)
- Secure login/logout endpoints
- Username and email uniqueness enforcement

### Geolocation Features
- Geospatial queries using PostGIS
- Search for gigs, skills, and talents within a distance from user location
- Distance-based ordering of results

### API Endpoints

#### Authentication (`/api/auth/`)

**Session Authentication (primary for web/admin):**
- `POST /register/` - Register a new user
- `POST /login/` - Login and create session
- `POST /logout/` - Logout and terminate session
- `GET /user/` - Get authenticated user profile
- `POST /change-password/` - Change user password
- `POST /change-email/` - Change user email
- `DELETE /delete-account/` - Delete user account
- `PATCH /update-location/` - Update user location (geolocation)

**Token Authentication (for mobile apps/SPAs):**
- `POST /token/obtain/` - Obtain authentication token (username + password)
- `POST /token/refresh/` - Refresh authentication token
- `POST /token/logout/` - Logout and delete token

#### Profiles (`/api/profile/`)
- `GET /retrieve/` - Get authenticated user profile
- `PATCH /update/` - Update authenticated user profile

#### Skills (`/api/skills/`)
- `GET /list/?talent=<uuid>` - List skills by talent
- `GET /retrieve/<uuid:skill_id>` - Get single skill
- `POST /create/` - Create skill
- `PATCH /update/<uuid:skill_id>` - Update skill
- `DELETE /delete/<uuid:skill_id>` - Delete skill
- `GET /my-skills/` - Get current user's skills
- `GET /search/?latitude=&longitude=&distance=&search=&proficiency=` - Search skills

#### Gigs (`/api/gigs/`)
- `GET /list/?talent=<uuid>` - List gigs by talent
- `GET /retrieve/<uuid:gig_id>` - Get single gig
- `POST /create/` - Create gig
- `PATCH /update/<uuid:gig_id>` - Update gig
- `DELETE /delete/<uuid:gig_id>` - Delete gig
- `GET /my-gigs/` - Get current user's gigs
- `GET /search/?latitude=&longitude=&distance=&search=` - Search gigs by location

#### Contracts (`/api/contracts/`)
- `GET /list/` - List current user's contracts (as client or talent)
- `GET /retrieve/<uuid:contract_id>` - Get single contract
- `POST /create/` - Create contract (uses gig's `price` and `price_type` if not provided)
- `PATCH /update/<uuid:contract_id>` - Update contract (updateable fields: `status`, `price`, `price_type`)
- `DELETE /delete/<uuid:contract_id>` - Delete contract
- `PATCH /accept/<uuid:contract_id>/` - Accept a contract proposal (sets client and status to ACTIVE)

#### Reviews (`/api/reviews/`)
- `GET /list/?gig=<uuid>` - Get all reviews for a gig
- `GET /retrieve/<uuid:review_id>` - Get single review
- `POST /create/` - Create review (client only: `contract`, `client_review`, `client_satisfaction`)
- `PATCH /update/<uuid:review_id>` - Update review (unified `review` and `satisfaction` fields, auto-routed to client or talent based on role)
- `GET /my-reviews/` - List current user's reviews (as client or talent)

#### Talents (`/api/talents/`)
- `GET /search/?latitude=&longitude=&distance=` - Search talents by location (includes skills)

#### Chat (`/api/chat/`)
- `GET /rooms/` - List chat rooms for authenticated user
- `GET /rooms/{room_id}/messages/` - Get messages in a chat room
- `POST /rooms/{room_id}/messages/` - Send a message to a chat room

## Tech Stack

- **Framework**: Django 6.0
- **Language**: Python 3.12.3
- **Database**: PostgreSQL with PostGIS
- **API**: Django REST Framework
- **Auth**: Token Authentication + Session Authentication

## Installation

### Prerequisites
- Python 3.12.3
- PostgreSQL with PostGIS extension
- Virtual environment (venv)

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd pahoy-backend
```

2. Create and activate virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate  # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
- Ensure `.env` file exists with required environment variables

5. Set up database:
```bash
createdb pahoy
cd pahoy-backend/pahoy
python manage.py migrate
```

6. Create superuser (optional):
```bash
python manage.py createsuperuser
```

7. Run development server:
```bash
python manage.py runserver
```

## Project Structure

```
pahoy-backend/
├── pahoy/
│   ├── accounts/              # User accounts app (COMPLETED)
│   │   ├── models.py         # Custom User model
│   │   ├── views.py          # Authentication views
│   │   ├── serializers.py    # DRF serializers
│   │   └── urls.py           # Account routes
│   ├── blog/                  # Blog app (COMPLETED)
│   │   ├── models.py         # Post and Category models
│   │   ├── views.py
│   │   ├── admin.py
│   │   └── migrations/
│   ├── chat/                  # Chat app (COMPLETED)
│   │   ├── models.py         # ChatRoom and Message models
│   │   ├── views.py
│   │   ├── serializers.py    # DRF serializers
│   │   ├── urls.py
│   │   └── migrations/
│   ├── clients/               # Client profile app (COMPLETED)
│   │   ├── models.py         # ClientProfile model
│   │   └── views.py
│   ├── contracts/             # Contract app (COMPLETED)
│   │   ├── models.py         # Contract model
│   │   ├── serializers.py    # DRF serializers
│   │   ├── views.py          # CRUD + accept proposal endpoint
│   │   └── urls.py           # Contract routes
│   ├── gigs/                  # Gig app (COMPLETED)
│   │   ├── models.py         # Gig model
│   │   ├── serializers.py    # DRF serializers
│   │   ├── views.py          # CRUD + geolocation search
│   │   └── urls.py           # Gig routes
│   ├── knowledge/             # Knowledge base app (PLANNED)
│   │   ├── models.py         # Knowledge model (pending)
│   │   ├── views.py
│   │   └── migrations/
│   ├── kyc/                   # KYC verification app (COMPLETED)
│   │   ├── models.py         # KYC model with document storage
│   │   ├── views.py
│   │   └── migrations/
│   ├── pahoy/                 # Core project settings
│   │   ├── settings.py       # Settings loader
│   │   ├── base.py           # Base configuration
│   │   ├── dev.py            # Development settings
│   │   └── prod.py           # Production settings
│   ├── profiles/              # Profile app (COMPLETED)
│   │   ├── models.py         # Profile model with geolocation
│   │   ├── serializers.py    # DRF serializers
│   │   ├── views.py          # CRUD + location update
│   │   └── urls.py           # Profile routes
│   ├── reviews/               # Review app (COMPLETED)
│   │   ├── models.py         # ContractCrossReview model
│   │   ├── serializers.py    # DRF serializers
│   │   ├── views.py          # CRUD operations
│   │   └── urls.py           # Review routes
│   ├── skills/                # Skills app (COMPLETED)
│   │   ├── models.py         # Skill model
│   │   ├── serializers.py    # DRF serializers
│   │   ├── views.py          # CRUD + geolocation search
│   │   └── urls.py           # Skill routes
│   ├── support/               # Support ticket app (PLANNED)
│   │   ├── models.py         # Support model (pending)
│   │   ├── views.py
│   │   └── migrations/
│   ├── talents/               # Talents app (COMPLETED)
│   │   ├── models.py         # TalentProfile model
│   │   ├── serializers.py    # DRF serializers
│   │   ├── views.py          # Location-based search
│   │   └── urls.py           # Talent routes
│   └── manage.py
├── .ebextensions/             # Elastic Beanstalk configuration
│   ├── gdal.config
│   └── wsgi_override.config
├── .github/
│   └── workflows/             # CI/CD workflows
│       └── deploy.yml
├── .env                       # Environment variables
├── .gitignore                 # Git ignore rules
├── requirements.txt           # Python dependencies
└── README.md
```

## Application Status

### ✅ Completed

- **Accounts App** - User authentication and management (COMPLETED)
  - Custom User model with UUID primary keys
  - Session-based authentication
  - Token-based authentication
  - User registration with validation
  - Login/logout endpoints
  - User profile retrieval
  - Password and email change
  - Account deletion
  - Location update

- **Profiles App** - Extended user information (COMPLETED)
  - Profile model with geolocation (PointField)
  - Profile retrieval and update
  - Location update endpoint

- **Skills App** - Skill management for talents (COMPLETED)
  - CRUD operations
  - List by talent
  - My-skills endpoint
  - Search with location, text, and proficiency filters
  - Validation for all fields

- **Gigs App** - Gig creation and management (COMPLETED)
  - CRUD operations
  - List by talent
  - My-gigs endpoint
  - Search with location-based filtering
  - Image URIs and tags support

- **Contracts App** - Gig contract lifecycle management (COMPLETED)
  - CRUD operations
  - Contract creation with gig defaults (price, price_type)
  - Contract acceptance endpoint (sets client and status to ACTIVE)
  - Status tracking (Activo, Concluido, Confirmado, Disputa, Cancelado)
  - Price and price type management (FIXED/HOURLY)
  - Client-Gig relationship
  - List returns contracts where user is client or talent

- **Reviews App** - Client and talent review system (COMPLETED)
  - Review listing by gig
  - Review creation (client only)
  - Review update with role-based routing (client/talent)
  - Unified `review` and `satisfaction` fields
  - User review listing

- **Talents App** - Talent search (COMPLETED)
  - Location-based search
  - Distance-based ordering
  - Includes skills in response

- **Clients App** - Client profile management (COMPLETED)
  - Signal-based creation when Profile is created

- **Chat App** - Real-time messaging (COMPLETED)
  - ChatRoom model with participants
  - Message model with file attachments
  - Contract-based room association
  - Message sync endpoint

- **Blog App** - Blog post management (COMPLETED)
  - Post model with categories
  - Status tracking (Draft, Published, Archived)
  - Featured image support
  - Slug generation and view counting

- **KYC App** - Identity verification (COMPLETED)
  - KYC verification model with document storage
  - One-to-one relationship with Profile

### 🚧 In Development

- **Billing App** - Client billing methods (pending)
- **Payment App** - Talent payment processing (pending)
- **WebSocket Integration** - Real-time chat via Django Channels

### 📋 Planned

- **Knowledge Base App** - Q&A system
- **Support App** - Support ticket system

## API Usage Examples

### Register User
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "password": "password123",
    "password_confirm": "password123"
  }'
```

### Login (Session)
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "password": "password123"
  }' \
  -c cookies.txt
```

### Get User Profile (Session)
```bash
curl -X GET http://localhost:8000/api/auth/user/ \
  -b cookies.txt
```

### Logout (Session)
```bash
curl -X POST http://localhost:8000/api/auth/logout/ \
  -b cookies.txt
```

### Update User Location (Session)
```bash
curl -X PATCH http://localhost:8000/api/auth/update-location/ \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{
    "latitude": 40.7128,
    "longitude": -74.0060
  }'
```

### Create Contract (uses gig's price/price_type)
```bash
curl -X POST http://localhost:8000/api/contracts/create/ \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{
    "gig": "uuid-of-gig",
    "price": 100.00,
    "price_type": "Fijo"
  }'
```

### Accept Contract Proposal
```bash
curl -X PATCH http://localhost:8000/api/contracts/accept/UUID-OF-CONTRACT/ \
  -b cookies.txt
```

### Token Authentication (for mobile apps/SPAs)

**Obtain Token:**
```bash
curl -X POST http://localhost:8000/api/auth/token/obtain/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "password": "password123"
  }'
```

**Make Requests with Token:**
```bash
curl -X GET http://localhost:8000/api/profile/retrieve/ \
  -H "Authorization: Token YOUR_TOKEN_HERE"
```

**Refresh Token:**
```bash
curl -X POST http://localhost:8000/api/auth/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{
    "token": "YOUR_TOKEN_HERE"
  }'
```

**Logout (Delete Token):**
```bash
curl -X POST http://localhost:8000/api/auth/token/logout/ \
  -H "Content-Type: application/json" \
  -d '{
    "token": "YOUR_TOKEN_HERE"
  }'
```

### Search Gigs by Location
```bash
curl -X GET "http://localhost:8000/api/gigs/search/?latitude=40.7128&longitude=-74.0060&distance=50&search=guitar" \
  -b cookies.txt
```

### Search Skills by Location
```bash
curl -X GET "http://localhost:8000/api/skills/search/?latitude=40.7128&longitude=-74.0060&distance=50&proficiency=4" \
  -b cookies.txt
```

### Search Talents by Location
```bash
curl -X GET "http://localhost:8000/api/talents/search/?latitude=40.7128&longitude=-74.0060&distance=50" \
  -b cookies.txt
```

### Chat API Examples

**List chat rooms:**
```bash
curl -X GET http://localhost:8000/api/chat/rooms/ \
  -b cookies.txt
```

**Send message:**
```bash
curl -X POST http://localhost:8000/api/chat/rooms/ROOM-ID/messages/ \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{
    "content": "Hello, how are you?"
  }'
```

## Geospatial Queries

The project uses PostGIS for geospatial queries:

- `dwithin` - Filter objects within a distance from a point
- `Distance` - Calculate distance between two points
- `Point` - Create point geometries from coordinates

Example search query:
```python
from django.contrib.gis.geos import Point
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.measure import D

client_point = Point(longitude, latitude, srid=4326)
gigs = Gig.objects.filter(
    talent__profile__location__dwithin=(client_point, D(km=50))
).annotate(distance=Distance("talent__profile__location", client_point))
```

## Common Commands

```bash
# Run development server
python manage.py runserver

# Run tests
python manage.py test

# Apply migrations
python manage.py migrate

# Create new migration
python manage.py makemigrations

# Create superuser
python manage.py createsuperuser

# Check for issues
python manage.py check
```

## Development Notes

- **Commit Format**: Angular Conventional Commits (e.g., `feat:`, `fix:`, `refactor:`)
- **Environment Files**: `base.py` → `dev.py` or `prod.py` inheritance chain
- **Database**: PostgreSQL with PostGIS extension required for geolocation features
- **Virtual Environment**: Located at `pahoy-backend/.venv`
- **All views**: Written as Class Based Views (APIView)
- **API Documentation**: See `api-spec.json` for complete OpenAPI 3.0 specification
- **Contract Creation**: Contracts can be created without specifying price/price_type; the gig's values will be used as defaults
- **Contract Acceptance**: Only contracts with status `PROPOSAL` can be accepted, which sets the client and changes status to `ACTIVE`

## License

MIT
