import os
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.http import Http404, HttpResponse
from .models import Result, Certificate
from .utils import generate_certificate_pdf, generate_verification_code
from courses.models import Course, Enrollment

# -------------------------------
# Teacher Certificates View
# -------------------------------
@login_required
def teacher_certificates(request):
    if request.user.profile.role != 'teacher':
        return redirect('dashboard')

    # Get all courses taught by the teacher
    courses = Course.objects.filter(teacher=request.user)

    # Dictionary to store course -> enrolled students with their results
    course_students = {}

    for course in courses:
        # Get all enrollments for this course
        enrollments = Enrollment.objects.filter(course=course).select_related('student')
        results_list = []

        # DummyResult class for students without a real Result
        class DummyResult:
            def __init__(self, student):
                self.id = None  # No ID since it's not saved
                self.student = student
                self.eligible_for_certificate = False
                self.teacher_awarded = False
                self.course = course

        for enrollment in enrollments:
            # Try to get the Result object for this student in this course
            result = Result.objects.filter(course=course, student=enrollment.student).first()
            if not result:
                # Use DummyResult if no result exists
                result = DummyResult(enrollment.student)
            results_list.append(result)

        course_students[course] = results_list

    return render(request, 'results/teacher_certificates.html', {
        'course_students': course_students
    })

# -------------------------------
# Teacher Dashboard
# -------------------------------
@login_required
def teacher_dashboard(request):
    if request.user.profile.role != 'teacher':
        return redirect('dashboard')

    eligible_results = Result.objects.filter(course__teacher=request.user)
    return render(request, 'results/teacher_dashboard.html', {
        'eligible_results': eligible_results,
    })

# -------------------------------
# Student Certificates
# -------------------------------
@login_required
def my_certificates(request):
    """
    Shows all certificates awarded to the logged-in student
    """
    # Get all certificates for the student
    certificates = Certificate.objects.filter(result__student=request.user).select_related('result', 'result__course')

    return render(request, 'results/my_certificates.html', {
        'certificates': certificates
    })

# -------------------------------
# Verify Certificate
# -------------------------------
@login_required
def verify_certificate(request, code):
    try:
        cert = Certificate.objects.get(verification_code=code)
    except Certificate.DoesNotExist:
        raise Http404("Certificate not found or invalid verification code.")
    return render(request, 'results/verify.html', {'certificate': cert})

# -------------------------------
# Award Certificate
# -------------------------------
@login_required
def award_certificate(request, result_id):
    result = get_object_or_404(Result, id=result_id)

    # Only the teacher of the course can award
    if request.user != result.course.teacher:
        return HttpResponse("You are not allowed to award this certificate.")

    # Award the certificate even if the student is not eligible
    result.teacher_awarded = True
    result.date_completed = timezone.now().date()
    result.save()

    # Create Certificate
    verification_code = generate_verification_code()
    cert = Certificate.objects.create(result=result, verification_code=verification_code)

    # Generate PDF
    logo_path = os.path.join(settings.MEDIA_ROOT, 'branding', 'logo.png')
    signature_path = os.path.join(settings.MEDIA_ROOT, 'branding', f'signature_{result.course.teacher.username}.png')
    pdf_relpath = generate_certificate_pdf(result, signature_path=signature_path, logo_path=logo_path)
    cert.pdf_file = pdf_relpath
    cert.save()

    # Send email
    subject = f"Your Certificate for {result.course.title}"
    html_message = render_to_string(
        'results/email/certificate_ready.html',
        {'result': result, 'certificate': cert, 'site_url': settings.SITE_URL}
    )
    plain_message = strip_tags(html_message)
    recipient = result.student.email
    if recipient:
        send_mail(subject, plain_message, settings.DEFAULT_FROM_EMAIL, [recipient], html_message=html_message)

    return redirect('results:teacher_certificates')
@login_required
def award_certificate_create(request, student_id, course_id):
    from django.contrib.auth import get_user_model
    User = get_user_model()

    student = get_object_or_404(User, id=student_id)
    course = get_object_or_404(Course, id=course_id)

    # Only teacher of the course can do this
    if request.user != course.teacher:
        return HttpResponse("You are not allowed to award this certificate.")

    # Create a Result if it doesn't exist
    result, created = Result.objects.get_or_create(
        student=student,
        course=course,
        defaults={'eligible_for_certificate': False}  # default false
    )

    # Award the certificate
    result.teacher_awarded = True
    result.date_completed = timezone.now().date()
    result.save()

    # Check if certificate already exists
    cert, cert_created = Certificate.objects.get_or_create(
        result=result,
        defaults={'verification_code': generate_verification_code()}
    )

    if cert_created:
        # Generate PDF only if new certificate
        logo_path = os.path.join(settings.MEDIA_ROOT, 'branding', 'logo.png')
        signature_path = os.path.join(settings.MEDIA_ROOT, 'branding', f'signature_{course.teacher.username}.png')
        pdf_relpath = generate_certificate_pdf(result, signature_path=signature_path, logo_path=logo_path)
        cert.pdf_file = pdf_relpath
        cert.save()

        # Generate site URL dynamically
        site_url = request.build_absolute_uri('/')[:-1]  # Removes trailing slash

        # Send email
        subject = f"Your Certificate for {course.title}"
        html_message = render_to_string(
            'results/email/certificate_ready.html',
            {'result': result, 'certificate': cert, 'site_url': site_url}
        )
        plain_message = strip_tags(html_message)
        recipient = student.email
        if recipient:
            send_mail(subject, plain_message, settings.DEFAULT_FROM_EMAIL, [recipient], html_message=html_message)

    # Redirect to teacher certificates page
    return redirect('results:teacher_certificates')