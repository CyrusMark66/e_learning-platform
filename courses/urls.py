from django.urls import path
from . import views

urlpatterns = [
    path('', views.course_list, name='course_list'),
    path('<int:course_id>/enroll/', views.enroll_course, name='enroll_course'),
     path('create/', views.create_course, name='create_course'),
     path('teacher/courses/', views.teacher_courses, name='teacher_courses'),
    
]
