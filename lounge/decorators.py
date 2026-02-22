"""
Custom decorators for role-based access control.
"""

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def admin_required(view_func):
    """
    Decorator that ensures user is logged in and has admin role.
    Redirects students to their dashboard.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('admin_login')
        if request.user.role != 'admin':
            messages.error(request, 'Access denied. Admin only.')
            return redirect('student_dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def student_required(view_func):
    """
    Decorator that ensures user is logged in and has student role.
    Redirects admins to admin dashboard.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('student_login')
        if request.user.role != 'student':
            messages.error(request, 'Access denied. Students only.')
            return redirect('admin_dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper
