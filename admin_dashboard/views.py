from django.shortcuts import render, redirect
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Count, Sum
from users.models import User
from courses.models import Course
from payments.models import Payment
from language.models import Language
from results.models import Certificate

# Restrict view to superusers only
def admin_required(user):
    return user.is_superuser

@user_passes_test(admin_required)
def admin_dashboard(request):
    # Summary counts
    users_count = User.objects.count()
    students_count = User.objects.filter(profile__role='student').count()
    teachers_count = User.objects.filter(profile__role='teacher').count()
    courses_count = Course.objects.count()
    payments_count = Payment.objects.count()
    revenue_total = Payment.objects.aggregate(total=Sum('amount'))['total'] or 0
    certificates_count = Certificate.objects.count()

    # Pending teachers
    pending_teachers = User.objects.filter(profile__role='teacher', is_active=False)

    # Analytics: Top 10 courses by enrollment
    enrollments_per_course = Course.objects.annotate(num_enrollments=Count('result')).order_by('-num_enrollments')[:10]
    course_labels = [c.title for c in enrollments_per_course]
    course_data = [c.num_enrollments for c in enrollments_per_course]

    # Top 5 languages by course count
    top_languages = Language.objects.annotate(num_courses=Count('course')).order_by('-num_courses')[:5]
    language_labels = [l.name for l in top_languages]
    language_data = [l.num_courses for l in top_languages]

    context = {
        'users_count': users_count,
        'students_count': students_count,
        'teachers_count': teachers_count,
        'courses_count': courses_count,
        'payments_count': payments_count,
        'revenue_total': revenue_total,
        'certificates_count': certificates_count,
        'pending_teachers': pending_teachers,
        'course_labels': course_labels,
        'course_data': course_data,
        'language_labels': language_labels,
        'language_data': language_data,
    }
    return render(request, 'admin_dashboard/dashboard.html', context)


# Approve a pending teacher
@user_passes_test(admin_required)
def approve_teacher(request, teacher_id):
    teacher = User.objects.get(id=teacher_id, profile__role='teacher')
    teacher.is_active = True
    teacher.save()
    return redirect('admin_dashboard:admin_dashboard')