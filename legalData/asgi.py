"""ASGI config for the legalData project."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "legalData.settings")

application = get_asgi_application()
