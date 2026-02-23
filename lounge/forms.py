"""
Forms for ContractFlow.
"""

from django import forms
from django.core.exceptions import ValidationError
from .models import User, StudentProfile, Expense
from .models import MenuItem


class StudentForm(forms.ModelForm):
    """
    Form for adding a new student.
    Creates both User and StudentProfile.
    Students login with student_id and password.
    """
    password = forms.CharField(widget=forms.PasswordInput, label='Password')

    class Meta:
        model = StudentProfile
        fields = ['full_name', 'student_id', 'photo', 'contract_amount']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Full Name'}),
            'student_id': forms.TextInput(attrs={'placeholder': 'Student ID'}),
            'contract_amount': forms.NumberInput(attrs={'placeholder': '0.00', 'step': '0.01', 'min': '0'}),
        }

    def clean_student_id(self):
        student_id = self.cleaned_data.get('student_id')
        if StudentProfile.objects.filter(student_id=student_id).exists():
            raise ValidationError('A student with this ID already exists.')
        return student_id

    def save(self, commit=True):
        # Create User - use student_id as username (students login with student_id)
        student_id = self.cleaned_data['student_id']
        user = User.objects.create_user(
            username=student_id,
            password=self.cleaned_data['password'],
            role='student'
        )
        # Create StudentProfile - current_balance set automatically in model save
        profile = super().save(commit=False)
        profile.user = user
        if commit:
            profile.save()
        return profile


class ExpenseForm(forms.ModelForm):
    """
    Form for adding expense to a student.
    Validation for negative balance happens in model.
    """
    class Meta:
        model = Expense
        fields = ['student', 'description', 'amount']
        widgets = {
            'description': forms.TextInput(attrs={'placeholder': 'e.g., Food, Drinks'}),
            'amount': forms.NumberInput(attrs={'placeholder': '0.00', 'step': '0.01', 'min': '0.01'}),
        }

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount and amount <= 0:
            raise ValidationError('Amount must be greater than zero.')
        return amount

    def clean(self):
        cleaned_data = super().clean()
        student = cleaned_data.get('student')
        amount = cleaned_data.get('amount')
        if student and amount:
            if amount > student.current_balance:
                raise ValidationError(
                    f'Expense amount (${amount}) exceeds current balance (${student.current_balance}). '
                    'Balance cannot go negative.'
                )
        return cleaned_data


class StudentLoginForm(forms.Form):
    """Form for student login using student_id and password."""
    student_id = forms.CharField(max_length=50, label='Student ID')
    password = forms.CharField(widget=forms.PasswordInput, label='Password')


class MenuOrderForm(forms.Form):
    """Simple order form for a menu item."""
    quantity = forms.IntegerField(min_value=1, initial=1, label='Quantity')
    dorm_number = forms.CharField(max_length=50, required=False, label='Dorm Number')


class MenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = ['name', 'description', 'price', 'available']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Item name', 'class': 'form-control form-control-lg'}),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Short description', 'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'class': 'form-control'}),
            'available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
