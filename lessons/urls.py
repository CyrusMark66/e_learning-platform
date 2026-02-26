from django.urls import path
from . import views

urlpatterns = [
    path('teacher/', views.teacher_lessons, name='teacher_lessons'),
    path('add/', views.add_lesson, name='add_lesson'),
    path('material/add/', views.add_material, name='add_material'),
    path('announcement/add/', views.add_announcement, name='add_announcement'),
    path('student/<int:course_id>/', views.student_lessons, name='student_lessons'),
    path('course/<int:course_id>/', views.student_course_content, name='student_course_content')
]
