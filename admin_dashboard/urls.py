from django.urls import path
from . import views

app_name = 'admin_dashboard'

urlpatterns = [
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('approve-teacher/<int:teacher_id>/', views.approve_teacher, name='approve_teacher'),
]