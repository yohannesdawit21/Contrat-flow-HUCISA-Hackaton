"""
ASGI config for student_lounge project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_lounge.settings')

application = get_asgi_application()
