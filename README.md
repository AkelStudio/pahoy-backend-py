# PaHoy Backend

The backend repository for the PaHoy marine navigation and weather data application.

## Authentication

PaHoy uses AWS Cognito as its authentication provider, supporting two authentication methods:

1. **JWT (JSON Web Token) Authentication** - For API clients and external applications
2. **Session Authentication** - For Django admin interface

### Authentication Methods

#### JWT Authentication (API)

JWT tokens are used for authenticating API requests. This is the default authentication method for all API endpoints.

**How it works:**
1. Client sends credentials (username/password) to `/accounts/login/`
2. Server validates credentials and returns JWT access and refresh tokens
3. Client includes access token in `Authorization: Bearer <token>` header for subsequent requests
4. Server validates token against AWS Cognito's JWKS endpoint
5. User is authenticated if token is valid and user exists locally

**Token Flow:**
```
Client → POST /accounts/login/ (username, password)
Server → Returns { access: "jwt_token", refresh: "refresh_token" }
Client → GET /accounts/user/ (Authorization: Bearer jwt_token)
Server → Validates token, returns user data
```

**JWT Configuration:**
- Algorithm: RS256 (asymmetric signing)
- Token type: ID tokens from Cognito
- User ID claim: `sub` (subject)
- Token validation: Performed against Cognito's JWKS endpoint

**Endpoints requiring JWT:**
- `GET /accounts/user/` - Get current user details
- `POST /accounts/logout/` - Logout (invalidates token client-side)

#### Session Authentication (Admin)

Session-based authentication is used for Django admin and internal tools. This method creates a session on the server and stores a session ID in a cookie.

**How it works:**
1. User visits `/admin/` and submits login form
2. Server validates credentials using Django's authentication backend
3. Session is created and session cookie is set
4. Subsequent requests include session cookie for authentication
5. Session expires after configured timeout or explicit logout

**Endpoints requiring Session Auth:**
- `GET /admin/` - Django admin interface
- `POST /admin/login/` - Admin login (handled by Django)

### Configuration

#### Environment Variables

Set these environment variables for authentication to work:

```bash
# AWS Cognito Configuration
AWS_REGION=us-east-1
COGNITO_USER_POOL_ID=us-east-1_ABCDEFGHIJ
COGNITO_USER_POOL_CLIENT_ID=clientid123

# Optional (defaults to us-east-1)
AWS_REGION=us-east-1
```

**Getting Cognito Configuration:**
1. Create a User Pool in AWS Cognito
2. Create a User Pool Client (App Client)
3. Configure the client with:
   - Enable username/password authentication
   - Enable Cognito JWT issuer
   - Set callback and logout URLs
4. Copy the User Pool ID and Client ID

#### Django Settings

Settings are loaded from environment-specific files:
- `pahoy/pahoy/base.py` - Base configuration
- `pahoy/pahoy/dev.py` - Development settings
- `pahoy/pahoy/prod.py` - Production settings

**Key Settings:**
```python
# Custom User Model
AUTH_USER_MODEL = 'accounts.User'

# JWT Configuration (djangorestframework-simplejwt)
SIMPLE_JWT = {
    'ALGORITHM': 'RS256',
    'JWK_URL': 'https://cognito-idp.us-east-1.amazonaws.com/us-east-1_ABCDEFGHIJ/.well-known/jwks.json',
    'ISSUER': 'https://cognito-idp.us-east-1.amazonaws.com/us-east-1_ABCDEFGHIJ',
    'AUDIENCE': 'clientid123',
    'USER_ID_CLAIM': 'sub',
}

# Authentication Classes
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
}

# Authentication Backends
AUTHENTICATION_BACKENDS = (
    'django.contrib.auth.backends.ModelBackend',
    'accounts.authentication.SessionAuthenticationBackend',
)
```

### API Endpoints

The accounts app provides the following REST API endpoints for user authentication and management.

#### Authentication Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/accounts/login/` | User login with username/password | No |
| POST | `/accounts/logout/` | Logout (client-side token invalidation) | Yes (JWT) |
| POST | `/accounts/register/` | Register new user in Cognito | No |
| POST | `/accounts/token/refresh/` | Refresh access token | No |
| GET | `/accounts/user/` | Get current user details | Yes (JWT) |

#### Detailed Endpoint Documentation

### /accounts/login/
**Method:** `POST`  
**Description:** Authenticates a user with username and password, returns JWT tokens  
**Authentication:** None (public endpoint)  
**Access:** Public

#### Request

**Headers:**
```
Content-Type: application/json
```

**Body Parameters:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| username | string | Yes | User's username (max 150 characters) |
| password | string | Yes | User's password (max 128 characters) |

**Example Request:**
```bash
curl -X POST http://localhost:8000/accounts/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "user@example.com",
    "password": "YourPassword123!"
  }'
```

#### Response

**Success (200 OK):**
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNjk1MTYyNDAwLCJpYXQiOjE2OTUxNTkwMDAsImp0aSI6IjEyMzQ1Njc4OTAiLCJ1c2VyX2lkIjoiNTUwZTg0MDAtZTI5Yi00MWQ0LWE3MTYtNDQ2NjU1NDQwMDAwIn0.abc123",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoicmVmcmVzaCIsImV4cCI6MTY5NTI0OTYwMCwiaWF0IjoxNjk1MTU5MDAwLCJqdGkiOiJhYmMxMjM0NTY3ODkwIiwidXNlcl9pZCI6IjU1MGU4NDAwLWUyOWItNDFkNC1hNzE2LTQ0NjY1NTQ0MDAwMCJ9.xyz789"
}
```

**Error Responses:**

| Status | Code | Description |
|--------|------|-------------|
| 400 Bad Request | `invalid_credentials` | Username or password is incorrect |
| 400 Bad Request | `account_inactive` | User account is not active |
| 400 Bad Request | `missing_fields` | Username or password field is missing |

**Error Response Example:**
```json
{
  "non_field_errors": [
    "Invalid credentials"
  ]
}
```

---

### /accounts/logout/
**Method:** `POST`  
**Description:** Logs out the current user (client-side token invalidation)  
**Authentication:** JWT Bearer Token  
**Access:** Authenticated users only

#### Request

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Body Parameters:** None

**Example Request:**
```bash
curl -X POST http://localhost:8000/accounts/logout/ \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
  -H "Content-Type: application/json"
```

#### Response

**Success (200 OK):**
```json
{
  "message": "Logged out successfully"
}
```

**Error Responses:**

| Status | Code | Description |
|--------|------|-------------|
| 401 Unauthorized | `invalid_token` | Token is malformed or expired |
| 401 Unauthorized | `missing_token` | No Authorization header provided |
| 403 Forbidden | `permission_denied` | User does not have required permissions |

---

### /accounts/register/
**Method:** `POST`  
**Description:** Registers a new user in AWS Cognito and creates local user record  
**Authentication:** None (public endpoint)  
**Access:** Public

#### Request

**Headers:**
```
Content-Type: application/json
```

**Body Parameters:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| username | string | Yes | Unique username (3-150 alphanumeric characters) |
| email | string | Yes | Valid email address |
| password | string | Yes | Password (8+ chars, uppercase, lowercase, digit) |

**Password Requirements:**
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit

**Example Request:**
```bash
curl -X POST http://localhost:8000/accounts/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newuser",
    "email": "newuser@example.com",
    "password": "SecurePass123!"
  }'
```

#### Response

**Success (201 Created):**
```json
{
  "message": "Registration successful"
}
```

**Error Responses:**

| Status | Code | Description |
|--------|------|-------------|
| 400 Bad Request | `username_taken` | Username already exists in Cognito |
| 400 Bad Request | `email_taken` | Email already registered |
| 400 Bad Request | `invalid_password` | Password doesn't meet requirements |
| 400 Bad Request | `invalid_username` | Username doesn't meet format requirements |
| 400 Bad Request | `invalid_email` | Email format is invalid |
| 500 Internal Server Error | `cognito_error` | Cognito registration failed |
| 503 Service Unavailable | `cognito_unreachable` | Unable to connect to AWS Cognito |

**Error Response Example:**
```json
{
  "error": "A user with this username already exists in Cognito"
}
```

---

### /accounts/token/refresh/
**Method:** `POST`  
**Description:** Refreshes an expired access token using a valid refresh token  
**Authentication:** None (public endpoint)  
**Access:** Public

#### Request

**Headers:**
```
Content-Type: application/json
```

**Body Parameters:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| refresh | string | Yes | Valid refresh token |

**Example Request:**
```bash
curl -X POST http://localhost:8000/accounts/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }'
```

#### Response

**Success (200 OK):**
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNjk1MTY2MDAwLCJpYXQiOjE2OTUxNTkwMDAsImp0aSI6IjEyMzQ1Njc4OTAiLCJ1c2VyX2lkIjoiNTUwZTg0MDAtZTI5Yi00MWQ0LWE3MTYtNDQ2NjU1NDQwMDAwIn0.newtoken"
}
```

**Error Responses:**

| Status | Code | Description |
|--------|------|-------------|
| 400 Bad Request | `missing_refresh` | Refresh token field is missing |
| 400 Bad Request | `invalid_refresh` | Refresh token is invalid or expired |

**Error Response Example:**
```json
{
  "error": "Invalid refresh token: Token is expired"
}
```

---

### /accounts/user/
**Method:** `GET`  
**Description:** Retrieves details of the currently authenticated user  
**Authentication:** JWT Bearer Token  
**Access:** Authenticated users only

#### Request

**Headers:**
```
Authorization: Bearer <access_token>
```

**Body Parameters:** None

**Example Request:**
```bash
curl http://localhost:8000/accounts/user/ \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

#### Response

**Success (200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "user@example.com",
  "email": "user@example.com",
  "is_active": true,
  "is_staff": false
}
```

**Response Fields:**
| Field | Type | Description |
|-------|------|-------------|
| id | string | User's UUID (string representation) |
| username | string | User's username |
| email | string | User's email address |
| is_active | boolean | Whether the account is active |
| is_staff | boolean | Whether user has admin access |

**Error Responses:**

| Status | Code | Description |
|--------|------|-------------|
| 401 Unauthorized | `invalid_token` | Token is malformed or expired |
| 401 Unauthorized | `missing_token` | No Authorization header provided |

#### Admin Endpoints

### Example Usage

#### API Authentication Flow

1. **Login:**
```bash
curl -X POST http://localhost:8000/accounts/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "user@example.com",
    "password": "YourPassword123!"
  }'
```

Response:
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

2. **Access Protected Endpoint:**
```bash
curl http://localhost:8000/accounts/user/ \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

Response:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "user@example.com",
  "email": "user@example.com",
  "is_active": true,
  "is_staff": false
}
```

3. **Refresh Token:**
```bash
curl -X POST http://localhost:8000/accounts/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }'
```

Response:
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

#### Django Admin

1. Navigate to `http://localhost:8000/admin/`
2. Log in with username and password (created via `createsuperuser`)
3. Access the admin dashboard to manage users

### Error Handling

#### Authentication Errors

| Error | HTTP Status | Description |
|-------|-------------|-------------|
| Invalid token | 401 | Token is malformed or signature verification failed |
| Expired token | 401 | Token has exceeded its validity period |
| Invalid credentials | 401 | Username/password mismatch |
| User inactive | 401 | User account has been deactivated |
| Missing authorization header | 401 | No JWT provided for protected endpoint |
| Cognito unreachable | 503 | Unable to connect to AWS Cognito service |

**Error Response Format:**
```json
{
  "detail": "Invalid token"
}
```

### Custom User Model

The project uses a custom User model with UUID4 primary keys:

```python
# pahoy/accounts/models.py

class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    password_hash = models.CharField(max_length=128, editable=False)
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    
    cognito_sub = models.CharField(max_length=255, unique=True, null=True, blank=True)
```

**Fields:**
- `id` - UUID4 primary key (globally unique identifier)
- `username` - Unique username for login
- `email` - Unique email address
- `password_hash` - Hashed password (not stored in plain text)
- `is_active` - Whether account is active
- `is_staff` - Whether user can access admin interface
- `is_superuser` - Whether user has all permissions
- `cognito_sub` - Cognito user identifier for sync

### Security Considerations

1. **JWT Tokens:**
   - Tokens are valid for the configured expiration period
   - Refresh tokens allow obtaining new access tokens
   - Implement token blacklist for proper logout (not yet implemented)

2. **Password Security:**
   - Passwords are hashed using Django's PBKDF2 implementation
   - Cognito manages passwords for registered users
   - Password requirements enforced at registration

3. **Cognito Integration:**
   - All token validation performed against Cognito's JWKS endpoint
   - JWT signature verification using RS256 algorithm
   - User sync between Cognito and local database

4. **Session Security:**
   - Session cookies use secure settings
   - Sessions expire after configurable timeout
   - CSRF protection enabled for admin interface

### Testing Authentication

Run the test suite to verify authentication:

```bash
# Activate virtual environment
source .venv/bin/activate

# Run tests
python manage.py test accounts
```

### Troubleshooting

**Common Issues:**

1. **"Token has expired"**
   - Refresh the access token using the refresh token endpoint
   - Or re-authenticate with credentials

2. **"Invalid authorization header"**
   - Ensure header format is `Bearer <token>` (no extra spaces)
   - Verify token is not empty

3. **"Unable to find matching key"**
   - Verify `COGNITO_USER_POOL_ID` and `AWS_REGION` are correct
   - Check Cognito User Pool Client configuration

4. **"User account is not active"**
   - Contact administrator to activate account
   - Or re-register if self-service registration is enabled

5. **Django Admin Login Not Working**
   - Ensure superuser exists: `python manage.py createsuperuser`
   - Verify `SessionAuthenticationBackend` is in `AUTHENTICATION_BACKENDS`
   - Check session cookie is being set (clear browser cookies if needed)

### Additional Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [AWS Cognito Documentation](https://docs.aws.amazon.com/cognito/)
- [JWT RFC 7519](https://datatracker.ietf.org/doc/html/rfc7519)
