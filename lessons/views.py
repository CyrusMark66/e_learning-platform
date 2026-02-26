from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Lesson, LessonMaterial, Announcement
from .forms import LessonForm, LessonMaterialForm, AnnouncementForm
from courses.models import Course
from courses.models import Course


@login_required
def teacher_lessons(request):
    lessons = Lesson.objects.filter(course__teacher=request.user)
    return render(request, 'lessons/teacher_lessons.html', {'lessons': lessons})

@login_required
def add_lesson(request):
    if request.method == 'POST':
        form = LessonForm(request.POST, user=request.user)
        if form.is_valid():
            lesson = form.save(commit=False)
            if lesson.course.teacher == request.user:
                lesson.save()
                return redirect('teacher_lessons')
    else:
        form = LessonForm(user=request.user)
    return render(request, 'lessons/add_lesson.html', {'form': form})

@login_required
def add_material(request):
    if request.method == 'POST':
        form = LessonMaterialForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            form.save()
            return redirect('teacher_lessons')
    else:
        form = LessonMaterialForm(user=request.user)
    return render(request, 'lessons/add_material.html', {'form': form})

@login_required
def add_announcement(request):
    if request.method == 'POST':
        form = AnnouncementForm(request.POST, user=request.user)
        if form.is_valid():
            form.save()
            return redirect('teacher_lessons')
    else:
        form = AnnouncementForm(user=request.user)
    return render(request, 'lessons/add_announcement.html', {'form': form})

@login_required
def student_lessons(request, course_id):
    # ensure student is enrolled
    course = get_object_or_404(Course, id=course_id)
    enrollment = course.objects.filter(student=request.user, course=course).first()

    if not enrollment:
        return render(request, 'lessons/access_denied.html', {'course': course})

    lessons = Lesson.objects.filter(course=course).prefetch_related('materials', 'announcements')
    return render(request, 'lessons/student_lessons.html', {'course': course, 'lessons': lessons})
@login_required
def student_course_content(request, course_id):
    # Get the course
    course = get_object_or_404(Course, id=course_id)
    
    # Get all lessons for this course, along with related materials and announcements
    lessons = Lesson.objects.filter(course=course).prefetch_related('materials', 'announcements')
    
    context = {
        'course': course,
        'lessons': lessons,
    }
    
    return render(request, 'lessons/course_content.html', context)