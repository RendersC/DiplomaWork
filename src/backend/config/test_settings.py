"""Tests need no running services: SQLite, photos in memory, jobs run at once."""
import os

os.environ.setdefault("DJANGO_SECRET_KEY", "only-for-tests-0123456789-0123456789")

from .settings import *  # noqa: E402, F403

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
S3_PUBLIC = STORAGES["public"]  # noqa: F405
STORAGES = STORAGES | {  # noqa: F405
    "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
    "public": {"BACKEND": "django.core.files.storage.InMemoryStorage",
               "OPTIONS": {"base_url": "/photos/"}},
}
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
CELERY_TASK_ALWAYS_EAGER = True
