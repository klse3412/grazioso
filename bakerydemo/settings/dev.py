import mimetypes

from .base import *  # noqa: F403, F401

mimetypes.add_type('application/javascript', '.js')

# Renditions belong to the current media root, which may be replaced on reload.
CACHES = {
    'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'},
    'renditions': {'BACKEND': 'django.core.cache.backends.dummy.DummyCache'},
}

DEBUG = True

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

WAGTAILADMIN_BASE_URL = 'http://127.0.0.1:8040'

ALLOWED_HOSTS = ['*']
