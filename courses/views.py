from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from .models import Course, Enrollment
from .forms import CourseForm
from language.models import Language



@login_required
def teacher_dashboard(request):
    enrollments = Enrollment.objects.filter(course__teacher=request.user).select_related('student', 'course')
    courses = Course.objects.filter(teacher=request.user)

    course_students = {}
    for course in courses:
        course_students[course] = enrollments.filter(course=course)

    return render(request, 'dashboard/teacher_dashboard.html', {
        'enrollments': enrollments,
        'courses': courses,
        'course_students': course_students
    })
def teacher_courses(request):
    # Simple placeholder view for now
    return render(request, "courses/teacher_courses.html")


@login_required
def course_list(request):
    language_id = request.GET.get('language')
    languages = Language.objects.all()

    if language_id:
        courses = Course.objects.filter(language_id=language_id)
    else:
        courses = Course.objects.all()

    return render(request, 'courses/course_list.html', {
        'courses': courses,
        'languages': languages,
        'selected_language': language_id,
    })


@login_required
def enroll_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    # Create enrollment for the student only
    Enrollment.objects.get_or_create(
        student=request.user,
        course=course
    )

    return redirect('dashboard')


@login_required
def create_course(request):
    if request.user.profile.role != 'teacher':
        return redirect('dashboard')

    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.teacher = request.user
            course.save()
            return redirect('dashboard')
    else:
        form = CourseForm()

    return render(request, 'courses/create_course.html', {'form': form})
