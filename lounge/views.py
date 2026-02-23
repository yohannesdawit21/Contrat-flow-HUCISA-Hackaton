"""
Views for ContractFlow.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.http import JsonResponse

from .models import StudentProfile, Expense, MenuItem
from .models import Order
from .forms import StudentForm, ExpenseForm, StudentLoginForm
from .decorators import admin_required, student_required
from .forms import MenuOrderForm
from .forms import MenuItemForm
from django.utils import timezone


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


def menu_list(request):
    """Show available menu items. Students can order from here."""
    items = MenuItem.objects.filter(available=True)
    form = MenuOrderForm()
    return render(request, 'menu.html', {'items': items, 'form': form})


@login_required
@student_required
def order_menu_item(request, item_id):
    """Place an order for a menu item; creates an Expense for the student."""
    item = get_object_or_404(MenuItem, pk=item_id, available=True)
    try:
        profile = request.user.student_profile
    except StudentProfile.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('student_dashboard')

    if request.method == 'POST':
        form = MenuOrderForm(request.POST)
        if form.is_valid():
            qty = form.cleaned_data['quantity']
            dorm = form.cleaned_data.get('dorm_number') or profile.dorm_number or ''
            total = item.price * qty
            # Create an Order record; admin will send and create actual Expense
            Order.objects.create(
                student=profile,
                menu_item=item,
                quantity=qty,
                amount=total,
                dorm_number=dorm,
                status=Order.Status.PLACED
            )
            messages.success(request, f'Order placed: {item.name} x{qty}. Waiting admin confirmation.')
            return redirect('menu')
        messages.error(request, 'Invalid order.')
    return redirect('menu')


# ------------------ Admin Menu Management ------------------
@login_required
@admin_required
def admin_menu_list(request):
    items = MenuItem.objects.all()
    return render(request, 'admin_menu_list.html', {'items': items})


@login_required
@admin_required
def admin_add_menu_item(request):
    if request.method == 'POST':
        form = MenuItemForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Menu item added.')
            return redirect('admin_menu_list')
    else:
        form = MenuItemForm()
    return render(request, 'admin_menu_form.html', {'form': form, 'title': 'Add Menu Item'})


@login_required
@admin_required
def admin_edit_menu_item(request, pk):
    item = get_object_or_404(MenuItem, pk=pk)
    if request.method == 'POST':
        form = MenuItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, 'Menu item updated.')
            return redirect('admin_menu_list')
    else:
        form = MenuItemForm(instance=item)
    return render(request, 'admin_menu_form.html', {'form': form, 'title': 'Edit Menu Item'})


@login_required
@admin_required
def admin_delete_menu_item(request, pk):
    item = get_object_or_404(MenuItem, pk=pk)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Menu item deleted.')
        return redirect('admin_menu_list')
    return render(request, 'admin_menu_confirm_delete.html', {'item': item})


@login_required
@admin_required
def admin_send_order(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if order.status == Order.Status.CANCELED:
        messages.error(request, 'Cannot send a canceled order.')
        return redirect('admin_orders_list')

    if request.method == 'POST':
        delivery_price = request.POST.get('delivery_price') or '0'
        admin_name = request.POST.get('admin_name') or request.user.get_full_name() or request.user.username
        dorm_number = request.POST.get('dorm_number') or order.dorm_number or ''
        try:
            delivery_price = float(delivery_price)
        except ValueError:
            delivery_price = 0

        # Create Expense (deduct from student's balance)
        total = float(order.amount) + float(delivery_price)
        expense = Expense.objects.create(
            student=order.student,
            description=f"Order: {order.menu_item.name} (x{order.quantity}) - Dorm: {dorm_number} - Sent by: {admin_name}",
            amount=total
        )
        order.delivery_price = delivery_price
        order.admin_name = admin_name
        order.dorm_number = dorm_number
        order.expense = expense
        order.status = Order.Status.SENT
        order.sent_at = timezone.now()
        order.save()
        messages.success(request, 'Order sent and expense recorded.')
        return redirect('admin_orders_list')

    # GET: show form to enter delivery price and admin name
    initial = {
        'delivery_price': 0,
        'admin_name': request.user.get_full_name() or request.user.username,
        'dorm_number': order.dorm_number or order.student.dorm_number,
    }
    return render(request, 'admin_order_send_form.html', {'order': order, 'initial': initial})


@login_required
@admin_required
def admin_cancel_order(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        # If already sent and has an expense, restore balance then delete expense
        if order.expense:
            student = order.expense.student
            student.current_balance += order.expense.amount
            student.save()
            order.expense.delete()
            order.expense = None
        order.status = Order.Status.CANCELED
        order.save()
        messages.success(request, 'Order canceled.')
        return redirect('admin_orders_list')
    return render(request, 'admin_menu_confirm_delete.html', {'item': order})


@login_required
@admin_required
def admin_orders_list(request):
    """List Order records created by students.

    Shows orders with status and admin actions.
    """
    orders = Order.objects.select_related('student', 'menu_item').all()
    return render(request, 'admin_orders_list.html', {'orders': orders})


# ------------------ Kitchen Dashboard & APIs ------------------
@login_required
@admin_required
def admin_kitchen_dashboard(request):
    """Kitchen dashboard for staff to monitor placed orders in near-real-time."""
    # initial load: show placed orders
    orders = Order.objects.select_related('student', 'menu_item').filter(status=Order.Status.PLACED).order_by('created_at')
    return render(request, 'admin_kitchen_dashboard.html', {'orders': orders})


@login_required
@admin_required
def admin_kitchen_refresh(request):
    """Return JSON list of recent placed orders for polling."""
    orders = Order.objects.select_related('student', 'menu_item').filter(status=Order.Status.PLACED).order_by('created_at')[:50]
    data = []
    for o in orders:
        data.append({
            'id': o.pk,
            'student': o.student.full_name,
            'dorm_number': o.dorm_number or o.student.dorm_number or '',
            'item': o.menu_item.name,
            'qty': o.quantity,
            'amount': float(o.amount),
            'placed_at': o.created_at.isoformat() if o.created_at else '',
        })
    return JsonResponse({'orders': data})


# ------------------ Student Order History ------------------
@login_required
@student_required
def student_orders(request):
    """Show a student's past orders and their status."""
    try:
        profile = request.user.student_profile
    except StudentProfile.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('student_dashboard')
    orders = Order.objects.filter(student=profile).select_related('menu_item').order_by('-created_at')
    return render(request, 'student_orders.html', {'orders': orders})


@login_required
@student_required
def order_receipt(request, pk):
    """Simple receipt page for an order."""
    order = get_object_or_404(Order, pk=pk)
    # Ensure student can only view their own orders
    if request.user.role == 'student' and order.student.user != request.user:
        return HttpResponseForbidden('Not allowed')
    return render(request, 'order_receipt.html', {'order': order})


# ==================== SHARED ====================

def logout_view(request):
    """Logout and redirect based on previous role."""
    logout(request)
    return redirect('admin_login')
