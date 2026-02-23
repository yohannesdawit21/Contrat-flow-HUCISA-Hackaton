"""
Django Admin configuration for Lounge app.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, StudentProfile, Expense
from .models import MenuItem


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User admin with role field."""
    list_display = ['username', 'email', 'role', 'is_staff']
    list_filter = ['role', 'is_staff']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Role', {'fields': ('role',)}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Role', {'fields': ('role',)}),
    )


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    """Student Profile admin."""
    list_display = ['full_name', 'student_id', 'contract_amount', 'current_balance', 'created_at']
    list_filter = ['created_at']
    search_fields = ['full_name', 'student_id']


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    """Expense admin."""
    list_display = ['student', 'description', 'amount', 'date']
    list_filter = ['date']
    search_fields = ['description', 'student__full_name']


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    """Admin for food & drink menu items."""
    list_display = ['name', 'price', 'available', 'created_at']
    list_filter = ['available', 'created_at']
    search_fields = ['name', 'description']
