from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from .forms import UserRegisterForm
from .models import Profile
from courses.models import Enrollment, Course
from assessments.models import Exam
from django.contrib import messages

# Home page
from django.shortcuts import render

def home(request):
    return render(request, 'home.html')

# Register
def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = form.cleaned_data.get('role')
            Profile.objects.create(user=user, role=role)
            return redirect('users:login')
    else:
        form = UserRegisterForm()
    return render(request, 'users/register.html', {'form': form})

#login
def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            # Redirect logic based on user type
            if user.is_staff:  # Admin user
                 return redirect('admin_dashboard:admin_dashboard')

            # If you have a profile with roles
            if hasattr(user, 'profile'):
                if user.profile.role == 'teacher':
                    return redirect('users:dashboard')
                elif user.profile.role == 'student':
                    return redirect('users:dashboard')

            # Default fallback redirect
            return redirect('users:dashboard')

        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'users/login.html', {'form': form})

# Dashboard
@login_required
def dashboard(request):
    # TEACHER DASHBOARD
    if request.user.profile.role == 'teacher':
        courses = Course.objects.filter(teacher=request.user)

        for course in courses:
            course.enrolled_students = Enrollment.objects.filter(
                course=course
            ).select_related('student')

            course.exam_list = Exam.objects.filter(course=course)

        return render(request, 'users/teacher_dashboard.html', {
            'courses': courses,
        })

    # STUDENT DASHBOARD
    elif request.user.profile.role == 'student':
        enrolled_courses = Enrollment.objects.filter(
            student=request.user
        ).select_related('course')

        for enrollment in enrolled_courses:
            enrollment.course.exam_list = Exam.objects.filter(
                course=enrollment.course
            )

        return render(request, 'users/student_dashboard.html', {
            'enrolled_courses': enrolled_courses,
        })

    # DEFAULT (role missing or invalid)
    else:
        return redirect('users:login')  # or show an error page
    
    


# Logout
def user_logout(request):
    logout(request)
    return redirect('users:login')