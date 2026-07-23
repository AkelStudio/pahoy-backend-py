# Database Specification - PaHoy Platform

**Database**: PostgreSQL with PostGIS Extension  
**ORM**: Django ORM  
**Encoding**: UTF-8  
**SRID**: 4326 (WGS84)

---

## Table of Contents

1. [Core Models](#core-models)
   - [User](#user)
   - [Profile](#profile)
2. [Profile Extensions](#profile-extensions)
   - [TalentProfile](#talentprofile)
   - [ClientProfile](#clientprofile)
3. [Talent-Related Models](#talent-related-models)
   - [Skill](#skill)
   - [Gig](#gig)
4. [Transactional Models](#transactional-models)
   - [Contract](#contract)
   - [ContractCrossReview](#contractcrossreview)
5. [Support Models](#support-models)
   - [KYC](#kyc)
   - [Post](#post)
   - [Category](#category)
6. [Pending Models](#pending-models)
   - [Chat](#chat)
   - [Payment](#payment)
   - [Billing](#billing)

---

## Core Models

### User

**Table Name**: `accounts_user`

**Description**: Custom user model extending Django's AbstractBaseUser. Used for authentication and account management.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUIDField | Primary Key, Default: uuid.uuid4 | Unique identifier for the user |
| username | CharField | Max: 150, Unique | Username for login |
| email | EmailField | Unique | Email address |
| location | PointField | SRID: 4326, Geography: True | User's geolocation (longitude, latitude) |
| created_at | DateTimeField | Auto_now_add | Timestamp of account creation |
| updated_at | DateTimeField | Auto_now | Last update timestamp |
| is_staff | BooleanField | Default: False | Admin site access |
| is_admin | BooleanField | Default: False | Admin privileges |
| is_active | BooleanField | Default: True | Account active status |
| is_anonymous | BooleanField | Default: False | Anonymous account flag |

**Encryption/Security**:
- Password: Hashed using Django's PBKDF2 algorithm (default)
- Location stored in WGS84 coordinate system

**Indexing**:
- `location` has `db_index=True` for geospatial queries
- Username and email have unique constraints

**Signals**:
- `post_save`: Creates associated Profile on user creation (except anonymous users)

---

### Profile

**Table Name**: `profiles_profile`

**Description**: Extended user information for authenticated users.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUIDField | Primary Key, Default: uuid.uuid4 | Unique identifier |
| user | OneToOneField | ForeignKey to User | Associated user account |
| first_name | CharField | Max: 70, Blank | First name |
| last_name | CharField | Max: 70, Blank | Last name |
| birth_date | DateField | Null, Blank | Date of birth |
| bio | TextField | Max: 500 chars, Blank | Bio/description |
| phone_number | CharField | Max: 15, Blank | Phone number |
| profile_pic | ImageField | Upload to: `{user_id}/` | Profile photograph |
| created_at | DateTimeField | Auto_now_add | Profile creation time |
| updated_at | DateTimeField | Auto_now | Last update time |
| kyc_verified | BooleanField | Default: False | KYC verification status |
| kyc_verified_date | DateTimeField | Null, Blank | KYC verification timestamp |

**File Storage**:
- Images stored at: `{user_id}/{uuid4}.{ext}`
- Note: Currently configured for local storage, TODO: S3 integration

**Encryption/Security**:
- Profile picture stored with UUID filename (obfuscated)
- Sensitive data handled via signals on user deletion

**Signals**:
- `post_save`: Creates Profile on User creation
- `post_delete`: Cleans sensitive data and anonymizes profile on user deletion

---

## Profile Extensions

### TalentProfile

**Table Name**: `talents_talentprofile`

**Description**: Extends Profile for users acting as freelancers (Talents).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUIDField | Primary Key, Default: uuid.uuid4 | Unique identifier |
| profile | OneToOneField | ForeignKey to Profile | Associated profile |

**Relationships**:
- One-to-One with Profile
- One-to-Many with Skill (through TalentProfile)
- One-to-Many with Gig (through TalentProfile)

**Signals**:
- `post_save`: Creates TalentProfile when Profile is created

---

### ClientProfile

**Table Name**: `clients_clientprofile`

**Description**: Extends Profile for users acting as clients.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUIDField | Primary Key, Default: uuid.uuid4 | Unique identifier |
| profile | OneToOneField | ForeignKey to Profile | Associated profile |

**Relationships**:
- One-to-One with Profile
- One-to-Many with Contract (through ClientProfile)

**Signals**:
- `post_save`: Creates ClientProfile when Profile is created

---

## Talent-Related Models

### Skill

**Table Name**: `skills_skill`

**Description**: Skills registered by Talents.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUIDField | Primary Key, Default: uuid.uuid4 | Unique identifier |
| talent | ForeignKey | TalentProfile | Associated TalentProfile |
| name | CharField | Max: 200 | Skill name |
| description | TextField | Max: 1200 chars | Skill description |
| proficiency | CharField | Choices: BEGINNER-ARTISAN (1-5) | Skill level |
| years | CharField | Choices: GROUP_A-E (0-7+) | Years of experience |

**Proficiency Choices**:
- `1` - BEGINNER: Aprendiz
- `2` - INTERMEDIATE: Principiante
- `3` - ADVANCED: Avanzado
- `4` - EXPERT: Experto
- `5` - ARTISAN: Artesano

**Years Choices**:
- `0` - GROUP_A: Hasta 1 año
- `1` - GROUP_B: De 1 a 3 años
- `3` - GROUP_C: De 3 a 5 años
- `5` - GROUP_D: de 5 a 7 años
- `7` - GROUP_E: Más de 7 años

**Relationships**:
- ForeignKey to TalentProfile with `related_name='skills'`

---

### Gig

**Table Name**: `gigs_gig`

**Description**: Services/offers posted by Talents.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUIDField | Primary Key, Default: uuid.uuid4 | Unique identifier |
| talent | ForeignKey | TalentProfile | Associated TalentProfile |
| name | CharField | Max: 255 | Gig name/title |
| description | TextField | - | Detailed description |
| images_uris | JSONField | - | Array of image URLs/paths |
| price | DecimalField | Max: 10 digits, 2 decimals | Gig price |
| is_active | BooleanField | Default: True | Active/inactive status |
| created_at | DateTimeField | Auto_now_add | Creation timestamp |
| updated_at | DateTimeField | Auto_now | Last update timestamp |
| tags | JSONField | - | Array of tag strings |

**Relationships**:
- ForeignKey to TalentProfile with `on_delete=models.CASCADE`

**File Storage**:
- Images stored at: `{user_id}/gig/{uuid4}.{ext}`

---

## Transactional Models

### Contract

**Table Name**: `contracts_contract`

**Description**: Agreements between Clients and Gigs.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUIDField | Primary Key, Default: uuid.uuid4 | Unique identifier |
| gig | ForeignKey | Gig | Associated gig (null=True) |
| client | ForeignKey | ClientProfile | Associated client |
| status | CharField | Choices: ACTIVE, CONCLUDED, CONFIRMED, DISPUTE, CANCELLED | Contract status |
| price | DecimalField | Max: 10 digits, 2 decimals, Null | Contract price |
| price_type | CharField | Choices: FIXED, HOURLY | Price model type |
| created_at | DateTimeField | Auto_now_add | Creation timestamp |
| updated_at | DateTimeField | Auto_now | Last update timestamp |

**Status Choices**:
- `ACTIVE`: Contrato activo
- `CONCLUDED`: Contratación concluida
- `CONFIRMED`: Contrato confirmado
- `DISPUTE`: Contrato en disputa
- `CANCELLED`: Contrato cancelado

**Price Type Choices**:
- `FIXED`: Precio fijo por contrato
- `HOURLY`: Precio por horas de trabajo

**Relationships**:
- ForeignKey to Gig with `on_delete=models.DO_NOTHING`
- ForeignKey to ClientProfile with `on_delete=models.CASCADE`

**Signals**:
- Validation in serializer prevents updates on concluded/cancelled contracts

---

### ContractCrossReview

**Table Name**: `reviews_contractcrossreview`

**Description**: Mutual reviews for contracts (client + talent feedback).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUIDField | Primary Key, Default: uuid.uuid4 | Unique identifier |
| contract | ForeignKey | Contract | Associated contract |
| client_review | TextField | Max: 1200 chars, Blank | Client's review text |
| client_satisfaction | PositiveSmallIntegerField | Choices: 1-5, Null | Client satisfaction rating |
| talent_review | TextField | Max: 1200 chars, Blank | Talent's review text |
| talent_satisfaction | PositiveSmallIntegerField | Choices: 1-5, Null | Talent satisfaction rating |

**Satisfaction Choices**:
- `1` - MUY_INSATISFECHO: Muy insatisfecho
- `2` - INSATISFECHO: Insatisfecho
- `3` - NEUTRAL: Neutral
- `4` - SATISFECHO: Satisfecho
- `5` - MUY_SATISFECHO: Muy satisfecho

**Relationships**:
- ForeignKey to Contract with `on_delete=models.DO_NOTHING`

---

## Support Models

### KYC

**Table Name**: `kyc_kyc`

**Description**: KYC (Know Your Customer) verification documents.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUIDField | Primary Key, Default: uuid.uuid4 | Unique identifier |
| profile | OneToOneField | Profile | Associated profile |
| kyc_pic | ImageField | Upload to: `{user_id}/kyc/` | KYC profile photo |
| kyc_document | ImageField | Upload to: `{user_id}/kyc/` | KYC document image |
| kyc_document_number | CharField | Max: 25, Blank | Document number |
| created_at | DateTimeField | Auto_now_add | Submission timestamp |

**File Storage**:
- Both images stored at: `{user_id}/kyc/{uuid4}.{ext}`
- Note: Currently configured for local storage

**Relationships**:
- One-to-One with Profile

---

### Post

**Table Name**: `blog_post`

**Description**: Platform blog posts.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | AutoField | Primary Key | Auto-incrementing ID |
| title | CharField | Max: 255 | Post title |
| slug | SlugField | Max: 255, Unique per published_at | URL-friendly identifier |
| summary | TextField | Max: 500 chars, Blank | SEO excerpt |
| content | TextField | - | Main content |
| featured_image | ImageField | Upload to: `blog/featured/{year}/{month}/` | Featured image |
| author | ForeignKey | User | Post author |
| category | ForeignKey | Category, Null | Post category |
| status | PositiveSmallIntegerField | Choices: DRAFT, PUBLISHED, ARCHIVED | Publishing status |
| views_count | PositiveIntegerField | Default: 0 | View counter |
| allow_comments | BooleanField | Default: False | Comment enable flag |
| created_at | DateTimeField | Auto_now_add | Creation timestamp |
| updated_at | DateTimeField | Auto_now | Last update timestamp |
| published_at | DateTimeField | Default: now, Null | Publication timestamp |

**Status Choices**:
- `1` - DRAFT: Draft
- `2` - PUBLISHED: Published
- `3` - ARCHIVED: Archived

**Relationships**:
- ForeignKey to User (author) with `on_delete=models.DO_NOTHING`
- ForeignKey to Category with `on_delete=models.SET_NULL`

**Indexing**:
- Index on `-published_at`
- Index on `status`
- Unique constraint: `slug` + `published_at`

---

### Category

**Table Name**: `blog_category`

**Description**: Blog post categories.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | AutoField | Primary Key | Auto-incrementing ID |
| name | CharField | Max: 100, Unique | Category name |
| slug | SlugField | Max: 100, Unique | URL-friendly identifier |

---

## Pending Models

### Chat

**Table Name**: `chat_chat` (Not yet implemented)

**Planned Fields**:
- `id`: UUIDField (Primary Key)
- `gig`: ForeignKey (Gig)
- `client`: ForeignKey (ClientProfile)
- `message`: TextField
- `created_at`: DateTimeField (Auto_now_add)

---

### Payment

**Table Name**: `talents_payment` (Not yet implemented)

**Planned Fields**:
- `id`: UUIDField (Primary Key)
- `name`: CharField
- `service_type`: CharField
- `account`: CharField
- `id_document`: CharField
- `talent`: ForeignKey (TalentProfile)

**Relationships**:
- ForeignKey to TalentProfile

---

### Billing

**Table Name**: `clients_billing` (Not yet implemented)

**Planned Fields**:
- `id`: UUIDField (Primary Key)
- `name`: CharField
- `service_type`: CharField
- `account`: CharField
- `id_document`: CharField
- `client`: ForeignKey (ClientProfile)

**Relationships**:
- ForeignKey to ClientProfile

---

## Entity Relationship Diagram (ERD)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                    User                                     │
│  - id (UUID PK)                                                             │
│  - username (Unique)                                                        │
│  - email (Unique)                                                           │
│  - location (PointField, SRID 4326)                                         │
│  - is_staff, is_admin, is_active, is_anonymous                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                            One-to-One │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                                   Profile                                   │
│  - id (UUID PK)                                                             │
│  - user (FK → User)                                                         │
│  - first_name, last_name, birth_date                                        │
│  - bio, phone_number, profile_pic                                           │
│  - kyc_verified, kyc_verified_date                                          │
└─────────────────────────────────────────────────────────────────────────────┘
                          │                             │
                  One-to-One                   One-to-One
                          │                             │
                          ▼                             ▼
┌────────────────────────────────┐    ┌────────────────────────────────┐
│                           TalentProfile                      ClientProfile│
│  - id (UUID PK)                │    │  - id (UUID PK)                │
│  - profile (FK → Profile)      │    │  - profile (FK → Profile)      │
└────────────────────────────────┘    └────────────────────────────────┘
        │                                     │
        │                                     │
        ▼                                     ▼
┌──────────────────────────────┐    ┌──────────────────────────────┐
│                         Skill                      Gig           │
│  - id (UUID PK)              │    │  - id (UUID PK)              │
│  - talent (FK)               │    │  - talent (FK)               │
│  - name, description         │    │  - name, description         │
│  - proficiency (1-5)         │    │  - images_uris (JSON)        │
│  - years (0-7+)              │    │  - price, is_active, tags    │
└──────────────────────────────┘    └──────────────────────────────┘
                                             │
                                             ▼
                                    ┌──────────────────────────────┐
│                                 Contract                         │
│  - id (UUID PK)                │
│  - gig (FK)                    │
│  - client (FK)                 │
│  - status (ACTIVE/CONCLUDED...)│
│  - price, price_type           │
└──────────────────────────────┘
                                             │
                                             ▼
                                    ┌──────────────────────────────┐
│                             ContractCrossReview                  │
│  - id (UUID PK)                │
│  - contract (FK)               │
│  - client_review, client_satisfaction (1-5)  │
│  - talent_review, talent_satisfaction (1-5)  │
└──────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                                  KYC (Support)                              │
│  - id (UUID PK)                                                             │
│  - profile (OneToOne → Profile)                                             │
│  - kyc_pic, kyc_document (ImageField)                                       │
│  - kyc_document_number                                                      │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                                 Blog (Post/Category)                        │
│  Post: id, title, slug, summary, content, featured_image                   │
│  Post: author (FK), category (FK), status (1-3)                            │
│  Post: views_count, allow_comments, published_at                           │
│  Category: id, name (Unique), slug (Unique)                                │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Database Security Notes

### Password Storage
- **Algorithm**: PBKDF2_SHA256 (Django default)
- **Iterations**: 260,000 (default)
- **Hashing**: Salted with 128-bit random salt
- **Storage**: Passwords never stored in plain text

### Geolocation
- **Coordinate System**: WGS84 (SRID 4326)
- **Storage**: PostGIS geography type for accurate distance calculations
- **Queries**: Uses PostGIS `dwithin()` and `ST_Distance()` functions

### File Storage
- **Profile/Pic**: `{user_id}/profile_{uuid}.{ext}`
- **Gig Images**: `{user_id}/gig_{uuid}.{ext}`
- **KYC Documents**: `{user_id}/kyc_{uuid}.{ext}`
- **Blog Images**: `blog/featured/{year}/{month}/`
- **Filename Obfuscation**: UUID-based filenames prevent user enumeration

---

## Geospatial Query Examples

### Find gigs within 50km
```python
from django.contrib.gis.geos import Point
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.measure import D

client_point = Point(longitude, latitude, srid=4326)
gigs = Gig.objects.filter(
    talent__profile__location__dwithin=(client_point, D(km=50))
).annotate(distance=Distance("talent__profile__location", client_point))
```

### Find skills by proficiency
```python
skills = Skill.objects.filter(
    talent__profile__location__dwithin=(client_point, D(km=50)),
    proficiency__gte=4
).order_by("distance")
```

### Find talents by location
```python
talents = TalentProfile.objects.filter(
    profile__location__dwithin=(client_point, D(km=30))
).annotate(distance=Distance("profile__location", client_point))
```

---

## Migration History

- **0001**: Initial migration for accounts and profiles
- **0002**: Update User options, created_at, updated_at fields
- **0003**: Add is_anonymous field to User
- **0004**: Add location field to User
- **0005**: Contract price and price_type fields (contracts app)
- **0006**: Contract update validation (prevents updates on concluded/cancelled)

---

## Notes

1. **UUID Primary Keys**: All main models use UUID4 for primary keys instead of sequential integers
2. **PostGIS Required**: Database must have PostGIS extension enabled for geospatial features
3. **Signal Handlers**: Automatic Profile, TalentProfile, and ClientProfile creation on User creation
4. **Data Cleanup**: User deletion triggers profile anonymization to protect sensitive data
5. **File Storage**: Currently local filesystem; configured for S3 in future
6. **Image Uploads**: All images use UUID-based filenames to prevent collision and enumeration
7. **JSON Fields**: Used for tags, images_uris, and other structured but flexible data