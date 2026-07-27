import json
import boto3
from botocore.exceptions import ClientError
import os

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = [
    'http://127.0.0.1:3000',
    'http://localhost:3000',
    'http://localhost:5173',
    'http://127.0.0.1:5173',
    'http://localhost:5174',
    'http://127.0.0.1:5174',
    'http://localhost:8000',
    'http://127.0.0.1:8000',
    'https://pahoy.online',
    'https://api.pahoy.online',
    'http://localhost:8100',
    'capacitor://localhost',
    'https://localhost',
    'http://localhost',
    'https://app.pahoy.online',
    ]

# CORS Configuration
CORS_ALLOWED_ORIGINS = [
    'http://127.0.0.1:3000',
    'http://localhost:3000',
    'http://localhost:5173',
    'http://127.0.0.1:5173',
    'http://localhost:5174',
    'http://127.0.0.1:5174',
    'http://localhost:8000',
    'http://127.0.0.1:8000',
    'https://pahoy.online',
    'https://api.pahoy.online',
    'http://localhost:8100',
    'capacitor://localhost',
    'https://localhost',
    'http://localhost',
    'https://app.pahoy.online',
]

CORS_ALLOW_CREDENTIALS = True

CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
    'X-Csrftoken',
    'X-CSRFToken'
]

CORS_ALLOW_METHODS = [
    'DELETE',
    'GET',
    'OPTIONS',
    'PATCH',
    'POST',
    'PUT',
]

# Cookie settings for cross-site requests
SESSION_COOKIE_SAMESITE = 'None'
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SAMESITE = 'None'
CSRF_COOKIE_SECURE = True

# CSRF trusted origins
CSRF_TRUSTED_ORIGINS = [
    'http://127.0.0.1:3000',
    'http://localhost:3000',
    'http://localhost:5173',
    'http://127.0.0.1:5173',
    'http://localhost:5174',
    'http://127.0.0.1:5174',
    'http://localhost:8000',
    'http://127.0.0.1:8000',
    'https://pahoy.online',
    'https://api.pahoy.online',
    'http://localhost:8100',
    'capacitor://localhost',
    'https://localhost',
    'http://localhost',
    'https://app.pahoy.online',
]

# Disable CSRF for token-based authentication
CSRF_COOKIE_HTTPONLY = False  # Allow JavaScript to read CSRF token if needed

# AWS DB access
DB_SECRET_NAME = "***REMOVED_SECRET_NAME***"
AWS_REGION = "us-east-1"


def get_db_secret():
    """
    Lee las credenciales de la base de datos desde AWS Secrets Manager.
    Usa caché simple para evitar llamadas repetidas.
    """
    client = boto3.client("secretsmanager", region_name=AWS_REGION)
    try:
        response = client.get_secret_value(SecretId=DB_SECRET_NAME)
        return json.loads(response["SecretString"])
    except ClientError as e:
        raise Exception(f"No se pudo obtener el secret de la DB: {e}")


# Leer credenciales una sola vez al iniciar la aplicación
_db_secret = get_db_secret()


STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "location": "media",
        },
    },
    "staticfiles": {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "location": "static",  # Places static files in a /static folder inside the bucket
        },
    },
}

AWS_STORAGE_BUCKET_NAME = '***REMOVED_BUCKET***'

AWS_S3_CUSTOM_DOMAIN = '***REMOVED_BUCKET***.s3.us-east-1.amazonaws.com'

AWS_LOCATION = 'static'

STATIC_URL = f'https://{AWS_S3_CUSTOM_DOMAIN}/{AWS_LOCATION}/'

STATICFILES_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases


DATABASES = {
    "default": {
        "ENGINE": 'django.contrib.gis.db.backends.postgis',
        "NAME": _db_secret["dbname"],
        "USER": _db_secret["username"],
        "PASSWORD": _db_secret["password"],
        "HOST": _db_secret["host"],
        "PORT": str(_db_secret.get("port", 5432)),
        "OPTIONS": {
            "connect_timeout": 5,
        },
    }
}
