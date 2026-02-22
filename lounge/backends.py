"""
Custom authentication backend for student login.
Allows students to login with student_id instead of username.
"""

from django.contrib.auth.backends import ModelBackend
from .models import User, StudentProfile


class StudentIDBackend(ModelBackend):
    """
    Authenticate students using student_id and password.
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        student_id = kwargs.get('student_id') or username
        if student_id is None or password is None:
            return None

        try:
            profile = StudentProfile.objects.select_related('user').get(student_id=student_id)
            user = profile.user
            if user.check_password(password) and user.role == 'student':
                return user
        except StudentProfile.DoesNotExist:
            return None
        return None
