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
- `POST /api/auth/change-password/` - Change user password
- `POST /api/auth/change-email/` - Change user email
- `DELETE /api/auth/delete-account/` - Delete user account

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
│   ├── accounts/              # User accounts app (IN DEVELOPMENT)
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
├── .gitignore                # Git ignore rules
├── requirements.txt          # Python dependencies
└── README.md
```

## Application Status

### ✅ Completed

- **Accounts App** - User authentication and management
  - Custom User model with UUID primary keys
  - Session-based authentication
  - User registration with validation (password strength, username/email uniqueness)
  - Login/logout endpoints
  - User profile retrieval
  - Django admin interface configured

### 🚧 In Development

- **Profile App** - Extended user information
  - Profile model (geolocation, photo, birth_date, nationality, ID document)
  - ClientProfile model (billing method integration)
  - TalentProfile model (payment method integration)
  - Skill model for talent profiles

### � Planned

- **Gig App** - Gig creation and management
- **Contract App** - Gig contract lifecycle management
- **Review App** - Client and talent review system
- **Chat App** - Real-time messaging via WebSockets
- **Billing App** - Client billing methods
- **Payment App** - Talent payment processing
- **Blog App** - Platform posts management
- **Knowledge Base App** - Q&A system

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

### Change Password
```bash
curl -X POST http://localhost:8000/api/auth/change-password/ \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionid=your-session-id" \
  -d '{
    "current_password": "current_password123",
    "new_password": "new_password123",
    "new_password_confirm": "new_password123"
  }'
```

### Change Email
```bash
curl -X POST http://localhost:8000/api/auth/change-email/ \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionid=your-session-id" \
  -d '{
    "new_email": "newemail@example.com",
    "password": "password123"
  }'
```

### Delete Account
```bash
curl -X DELETE http://localhost:8000/api/auth/delete-account/ \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionid=your-session-id" \
  -d '{
    "password": "password123"
  }'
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

## License

MIT
