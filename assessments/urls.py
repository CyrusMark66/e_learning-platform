from django.urls import path
from . import views

urlpatterns = [
    # Existing URLs
    path('course/<int:course_id>/exam/create/', views.create_exam, name='create_exam'),
    path('exam/<int:exam_id>/add-questions/', views.add_questions, name='add_questions'),
    path('exam/<int:exam_id>/submissions/', views.view_submissions, name='view_submissions'),
    path('student/exams/', views.student_exams, name='student_exams'),
    path('exam/<int:exam_id>/take/', views.take_exam, name='take_exam'),
    path('student/progress/', views.student_progress, name='student_progress'),

    # Teacher URLs
    path('teacher/course/<int:course_id>/exam/create/', views.create_exam, name='create_exam'),  # reuse existing create_exam
    path('teacher/course/<int:course_id>/exams/', views.teacher_course_exams, name='teacher_course_exams'),
]