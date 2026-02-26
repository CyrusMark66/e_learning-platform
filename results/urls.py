from django.urls import path
from . import views

app_name = 'results'

urlpatterns = [
    # Student views
    path("student/certificates/", views.my_certificates, name="my_certificates"),
    path("verify/<str:code>/", views.verify_certificate, name="verify_certificate"),

    # Teacher views
    path("teacher/dashboard/", views.teacher_dashboard, name="teacher_dashboard"),
    path("teacher/award/<int:result_id>/", views.award_certificate, name="award_certificate"),
    path("teacher/certificates/", views.teacher_certificates, name="teacher_certificates"),
    path(
    'teacher/award/create/<int:student_id>/<int:course_id>/',
    views.award_certificate_create,
    name='award_certificate_create'
),
path('student/certificates/', views.my_certificates, name='my_certificates'),
]