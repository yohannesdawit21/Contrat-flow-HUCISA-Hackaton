"""
WSGI config for student_lounge project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_lounge.settings')

application = get_wsgi_application()
