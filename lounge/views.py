"""
Views for ContractFlow.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden

from .models import StudentProfile, Expense
from .forms import StudentForm, ExpenseForm, StudentLoginForm
from .decorators import admin_required, student_required


# ==================== ADMIN VIEWS ====================

def admin_login_view(request):
    """Admin login using Django authentication (username/password)."""
    if request.user.is_authenticated:
        if request.user.role == 'admin':
            return redirect('admin_dashboard')
        return redirect('student_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            if user.role == 'admin':
                login(request, user)
                return redirect('admin_dashboard')
            messages.error(request, 'Admin access only. Use student login for students.')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'admin_login.html')


@login_required
@admin_required
def admin_dashboard(request):
    """Admin dashboard - overview of students and system."""
    students = StudentProfile.objects.all()
    total_students = students.count()
    total_balance = sum(s.current_balance for s in students)
    return render(request, 'admin_dashboard.html', {
        'students': students[:10],  # Recent 10
        'total_students': total_students,
        'total_balance': total_balance,
    })


@login_required
@admin_required
def student_list(request):
    """List all students."""
    students = StudentProfile.objects.all()
    return render(request, 'student_list.html', {'students': students})


@login_required
@admin_required
def add_student(request):
    """Add new student."""
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, f'Student {form.cleaned_data["full_name"]} added successfully.')
            return redirect('student_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm()
    return render(request, 'add_student.html', {'form': form})


@login_required
@admin_required
def student_detail(request, pk):
    """View student details and their expenses."""
    student = get_object_or_404(StudentProfile, pk=pk)
    expenses = student.expenses.all()
    return render(request, 'student_detail.html', {
        'student': student,
        'expenses': expenses,
    })


@login_required
@admin_required
def delete_student(request, pk):
    """Delete a student."""
    student = get_object_or_404(StudentProfile, pk=pk)
    if request.method == 'POST':
        name = student.full_name
        student.user.delete()  # Cascades to StudentProfile and Expenses
        messages.success(request, f'Student {name} has been deleted.')
        return redirect('student_list')
    return redirect('student_detail', pk=pk)


@login_required
@admin_required
def add_expense(request):
    """Add expense for a student."""
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Expense added successfully.')
            return redirect('student_detail', pk=form.cleaned_data['student'].pk)
        messages.error(request, 'Please correct the errors below.')
    else:
        form = ExpenseForm()
        student_id = request.GET.get('student')
        if student_id:
            try:
                student = StudentProfile.objects.get(pk=student_id)
                form.initial['student'] = student
            except StudentProfile.DoesNotExist:
                pass
    return render(request, 'add_expense.html', {'form': form})


@login_required
@admin_required
def delete_expense(request, pk):
    """Delete an expense and restore balance."""
    expense = get_object_or_404(Expense, pk=pk)
    if request.method == 'POST':
        student = expense.student
        # Restore balance before deleting
        student.current_balance += expense.amount
        student.save()
        expense.delete()
        messages.success(request, 'Expense deleted. Balance restored.')
        return redirect('student_detail', pk=student.pk)
    return redirect('student_detail', pk=expense.student.pk)


# ==================== STUDENT VIEWS ====================

def student_login_view(request):
    """Student login using student_id and password."""
    if request.user.is_authenticated:
        if request.user.role == 'student':
            return redirect('student_dashboard')
        return redirect('admin_dashboard')

    if request.method == 'POST':
        form = StudentLoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                student_id=form.cleaned_data['student_id'],
                password=form.cleaned_data['password'],
                backend='lounge.backends.StudentIDBackend'
            )
            if user:
                login(request, user)
                return redirect('student_dashboard')
            messages.error(request, 'Invalid Student ID or password.')
        else:
            messages.error(request, 'Please enter valid Student ID and password.')
    else:
        form = StudentLoginForm()
    return render(request, 'student_login.html', {'form': form})


@login_required
@student_required
def student_dashboard(request):
    """Student dashboard - view own profile and expenses only."""
    try:
        profile = request.user.student_profile
    except StudentProfile.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        logout(request)
        return redirect('student_login')
    expenses = profile.expenses.all()
    return render(request, 'student_dashboard.html', {
        'profile': profile,
        'expenses': expenses,
    })


# ==================== SHARED ====================

def logout_view(request):
    """Logout and redirect based on previous role."""
    logout(request)
    return redirect('admin_login')
