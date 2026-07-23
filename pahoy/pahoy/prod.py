import json
import boto3
from botocore.exceptions import ClientError
import os

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

ALLOWED_HOSTS = ["*"]  # TODO: Set allowed Hosts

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
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases


DATABASES = {
    "default": {
        "ENGINE": 'django.contrib.gis.db.backends.postgis',
        "NAME": DB_SECRET_NAME,  # _db_secret["dbname"],
        "USER": _db_secret["username"],
        "PASSWORD": _db_secret["password"],
        "HOST": _db_secret["host"],
        "PORT": str(_db_secret.get("port", 5432)),
        "OPTIONS": {
            "connect_timeout": 5,
        },
    }
}
