# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

ALLOWED_HOSTS = [
    "pahoy.online",
    "www.pahoy.online"
    ]


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases

DATABASES = {
        'default': {
            'ENGINE': 'django.contrib.gis.db.backends.postgis',
            'NAME': 'pahoy',
            'USER': 'postgres',
            'PASSWORD': '58994154Ra*',
            'HOST': 'localhost',
            'PORT': '5432',
        }
}
