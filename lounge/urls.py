"""
URL configuration for Lounge app.
"""

from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    # Admin URLs - /admin/dashboard/, /admin/students/, etc.
    path('', views.admin_login_view, name='admin_login'),
    path('admin-panel/', RedirectView.as_view(url='/admin/dashboard/', permanent=False)),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/students/', views.student_list, name='student_list'),
    path('admin/students/add/', views.add_student, name='add_student'),
    path('admin/students/<int:pk>/', views.student_detail, name='student_detail'),
    path('admin/students/<int:pk>/delete/', views.delete_student, name='delete_student'),
    path('admin/expense/add/', views.add_expense, name='add_expense'),
    path('admin/expense/<int:pk>/delete/', views.delete_expense, name='delete_expense'),
    # Admin menu management
    path('admin/menu/', views.admin_menu_list, name='admin_menu_list'),
    path('admin/menu/add/', views.admin_add_menu_item, name='admin_add_menu_item'),
    path('admin/menu/<int:pk>/edit/', views.admin_edit_menu_item, name='admin_edit_menu_item'),
    path('admin/menu/<int:pk>/delete/', views.admin_delete_menu_item, name='admin_delete_menu_item'),
    path('admin/orders/', views.admin_orders_list, name='admin_orders_list'),
    path('admin/orders/<int:pk>/send/', views.admin_send_order, name='admin_send_order'),
    path('admin/orders/<int:pk>/cancel/', views.admin_cancel_order, name='admin_cancel_order'),
    path('admin/kitchen/', views.admin_kitchen_dashboard, name='admin_kitchen_dashboard'),
    path('admin/kitchen/refresh/', views.admin_kitchen_refresh, name='admin_kitchen_refresh'),
    # Student URLs
    path('student/login/', views.student_login_view, name='student_login'),
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/menu/', views.menu_list, name='menu'),
    path('student/menu/order/<int:item_id>/', views.order_menu_item, name='order_menu_item'),
    path('student/orders/', views.student_orders, name='student_orders'),
    path('student/order/<int:pk>/receipt/', views.order_receipt, name='order_receipt'),
    # Shared
    path('logout/', views.logout_view, name='logout'),
]
