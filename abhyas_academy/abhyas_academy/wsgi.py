"""
WSGI config for Abhyas Academy project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abhyas_academy.settings')

application = get_wsgi_application()
