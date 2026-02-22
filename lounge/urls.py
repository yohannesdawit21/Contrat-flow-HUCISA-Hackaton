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
    # Student URLs
    path('student/login/', views.student_login_view, name='student_login'),
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    # Shared
    path('logout/', views.logout_view, name='logout'),
]
