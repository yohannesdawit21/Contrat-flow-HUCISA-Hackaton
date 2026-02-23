"""
Models for ContractFlow.
"""

from django.contrib.auth.models import AbstractUser, UserManager as AuthUserManager
from django.db import models
from django.core.exceptions import ValidationError


# Role choices for user types
class UserRole(models.TextChoices):
    ADMIN = 'admin', 'Admin'
    STUDENT = 'student', 'Student'


class UserManager(AuthUserManager):
    """Custom manager to set role when creating superuser."""

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault('role', UserRole.ADMIN)
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return super().create_superuser(username, email, password, **extra_fields)


class User(AbstractUser):
    """
    Custom User model extending AbstractUser.
    Adds role field to distinguish between admin and student.
    """
    role = models.CharField(
        max_length=10,
        choices=UserRole.choices,
        default=UserRole.STUDENT
    )
    objects = UserManager()

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'


class StudentProfile(models.Model):
    """
    Student profile linked to User.
    Stores contract amount, balance, and photo.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='student_profile'
    )
    full_name = models.CharField(max_length=200)
    student_id = models.CharField(max_length=50, unique=True)
    dorm_number = models.CharField(max_length=50, blank=True)
    photo = models.ImageField(
        upload_to='student_photos/',
        blank=True,
        null=True
    )
    contract_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )
    current_balance = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Student Profile'
        verbose_name_plural = 'Student Profiles'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} ({self.student_id})"

    def save(self, *args, **kwargs):
        # When creating new student, set current_balance = contract_amount
        if not self.pk:
            self.current_balance = self.contract_amount
        super().save(*args, **kwargs)


class Expense(models.Model):
    """
    Expense record for a student (food, drinks, etc.)
    Deducts from student's current_balance.
    """
    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='expenses'
    )
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(auto_now_add=True)

    class Meta:
        verbose_name = 'Expense'
        verbose_name_plural = 'Expenses'
        ordering = ['-date']

    def __str__(self):
        return f"{self.student.full_name} - {self.description}: ${self.amount}"

    def clean(self):
        """Validate that expense won't make balance negative."""
        if self.pk:  # Updating existing expense - skip validation
            return
        if self.student and self.amount:
            if self.amount > self.student.current_balance:
                raise ValidationError(
                    f'Expense amount (${self.amount}) exceeds current balance (${self.student.current_balance}). '
                    'Balance cannot go negative.'
                )

    def save(self, *args, **kwargs):
        # Full clean to run validation
        self.full_clean()
        # Subtract from balance only when creating new expense
        if not self.pk:
            self.student.current_balance -= self.amount
            self.student.save()
        super().save(*args, **kwargs)


class MenuItem(models.Model):
    """
    Food & Drink menu item for students to order.
    """
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Menu Item'
        verbose_name_plural = 'Menu Items'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - ${self.price}"


class Order(models.Model):
    """Represents a student order for a menu item.

    The actual balance deduction (Expense) happens when admin 'sends' the order.
    """
    class Status(models.TextChoices):
        PLACED = 'placed', 'Placed'
        SENT = 'sent', 'Sent'
        CANCELED = 'canceled', 'Canceled'

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='orders')
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    amount = models.DecimalField(max_digits=10, decimal_places=2)  # item price * qty
    delivery_price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLACED)
    admin_name = models.CharField(max_length=200, blank=True)
    dorm_number = models.CharField(max_length=50, blank=True)
    expense = models.OneToOneField(Expense, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.pk} {self.menu_item.name} x{self.quantity} for {self.student.full_name}"

    @property
    def total(self):
        return (self.amount or 0) + (self.delivery_price or 0)
