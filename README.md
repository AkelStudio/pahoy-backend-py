# PaHoy - Backend

A freelancing platform backend built with Django 6.0 that connects nearby clients with freelancers (Talents) through geolocation-based gig discovery.

## Features

### Authentication & User Management
- Custom user model with UUID primary keys
- Session-based authentication
- User registration with validation
- Secure login/logout endpoints
- Password strength requirements (min 8 characters)
- Username and email uniqueness enforcement

### API Endpoints

#### Authentication
- `POST /api/auth/register/` - Register a new user
- `POST /api/auth/login/` - Login and create session
- `POST /api/auth/logout/` - Logout and terminate session
- `GET /api/auth/user/` - Get authenticated user profile

#### Admin
- `GET /admin/` - Django admin interface

### Development Features
- CORS handling for cross-origin requests
- Django REST Framework integration
- PostgreSQL with PostGIS support for geolocation features
- Environment-specific configuration (dev/prod)
- Virtual environment setup

## Tech Stack

- **Framework**: Django 6.0
- **Language**: Python 3.12.3
- **Database**: PostgreSQL with PostGIS
- **API**: Django REST Framework
- **Auth**: Session Authentication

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
- Copy `.env.example` to `.env` (if available)
- Set required environment variables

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
│   ├── accounts/              # User accounts app
│   │   ├── models.py         # Custom User model
│   │   ├── views.py          # Authentication views
│   │   ├── serializers.py    # DRF serializers
│   │   └── urls.py           # Account routes
│   ├── pahoy/                # Core project settings
│   │   ├── settings.py       # Settings loader
│   │   ├── base.py           # Base configuration
│   │   ├── dev.py            # Development settings
│   │   └── prod.py           # Production settings
│   └── manage.py
├── .env                      # Environment variables
├── requirements.txt          # Python dependencies
└── README.md
```

## Current Status

- ✅ Custom User model with UUID primary keys
- ✅ User registration with validation
- ✅ Session-based authentication
- ✅ Login/logout endpoints
- ✅ CORS handling
- ✅ Django REST Framework integration
- 🚧 Profile models (ClientProfile, TalentProfile)
- 🚧 Gig management
- 🚧 Contract management
- 🚧 Review system
- 🚧 Chat functionality
- 🚧 Billing & Payment
- 🚧 Blog & Knowledge Base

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

### Login
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "password": "password123"
  }'
```

### Get User Profile
```bash
curl -X GET http://localhost:8000/api/auth/user/ \
  -H "Cookie: sessionid=your-session-id"
```

### Logout
```bash
curl -X POST http://localhost:8000/api/auth/logout/ \
  -H "Cookie: sessionid=your-session-id"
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

## License

MIT
