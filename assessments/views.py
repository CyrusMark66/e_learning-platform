from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Exam, Question, Submission
from .forms import ExamForm, QuestionForm
from courses.models import Course, Enrollment
from django.http import HttpResponseForbidden, HttpResponseBadRequest
from django.utils import timezone

@login_required
def create_exam(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    if request.user != course.teacher:
        return HttpResponseForbidden("You are not allowed to create an exam for this course.")

    if request.method == "POST":
        form = ExamForm(request.POST)
        if form.is_valid():
            exam = form.save(commit=False)
            exam.course = course
            # start_time comes from form cleaned_data
            start_time = form.cleaned_data.get('start_time')
            if start_time:
                # if naive datetime provided, assume local -> use as-is (or localize if needed)
                exam.start_time = start_time
            exam.save()
            return redirect('add_questions', exam_id=exam.id)
    else:
        form = ExamForm()
    return render(request, 'assessments/create_exam.html', {'form': form, 'course': course})


@login_required
def add_questions(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)

    # Only teacher who owns course can add questions
    if request.user != exam.course.teacher:
        return HttpResponseForbidden("Only the course teacher can add questions.")

    if request.method == "POST":
        form = QuestionForm(request.POST)
        if form.is_valid():
            q = form.save(commit=False)
            q.exam = exam
            q.save()
            return redirect('add_questions', exam_id=exam.id)
    else:
        form = QuestionForm()
    questions = exam.questions.all()
    return render(request, 'assessments/add_questions.html', {'form': form, 'exam': exam, 'questions': questions})


@login_required
def view_submissions(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)

    # Only teacher of the course can view submissions
    if request.user != exam.course.teacher:
        return HttpResponseForbidden("Not allowed.")
    submissions = Submission.objects.filter(exam=exam).select_related('student')
    return render(request, 'assessments/view_submissions.html', {'exam': exam, 'submissions': submissions})



@login_required

@login_required
def student_exams(request):
    enrollments = Enrollment.objects.filter(student=request.user).select_related('course')
    courses = [enrollment.course for enrollment in enrollments]
    exams = Exam.objects.filter(course__in=courses).select_related('course')

    submissions = {s.exam.id: s for s in Submission.objects.filter(student=request.user)}

    return render(request, 'assessments/student_exams.html', {
        'exams': exams,
        'submissions': submissions,
        'now': timezone.now(),
    })
@login_required
def take_exam(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    # ensure student is enrolled
    if not Enrollment.objects.filter(student=request.user, course=exam.course).exists() and request.user != exam.course.teacher:
        return HttpResponseForbidden("You are not enrolled in this course.")

    # check scheduling:
    if not exam.has_started:
        return render(request, 'assessments/exam_not_started.html', {'exam': exam})
    if exam.has_ended:
        return render(request, 'assessments/exam_ended.html', {'exam': exam})

    # Prevent opening a second submission if already submitted:
    submission, created = Submission.objects.get_or_create(student=request.user, exam=exam)
    # If submission already graded or marks_obtained not None and submitted_on is set, we can still allow view but not reattempt
    if submission.marks_obtained is not None and submission.submitted_on:
        # student has already submitted previously
        return render(request, 'assessments/exam_already_taken.html', {'exam': exam, 'submission': submission})

    questions = exam.questions.all()

    # Time left to display seconds for JS
    time_left = exam.time_left_seconds()

    if request.method == "POST":
        # Collect answers from POST (question IDs are stringified)
        answers = {str(q.id): request.POST.get(str(q.id)) for q in questions}
        submission.answers = answers

        # Auto-grade MCQs
        total_marks = 0
        if exam.exam_type == 'MCQ':
            for q in questions:
                if answers.get(str(q.id)) and answers.get(str(q.id)) == q.correct_option:
                    total_marks += q.marks
            submission.marks_obtained = total_marks
            submission.graded = True

        submission.submitted_on = timezone.now()
        submission.save()

        # Optionally create StudentProgress row
        # from .models import StudentProgress
        # StudentProgress.objects.create(...)

        return render(request, 'assessments/exam_result.html', {
            'exam': exam,
            'marks_obtained': submission.marks_obtained,
            'total_marks': sum(q.marks for q in questions)
        })

    return render(request, 'assessments/take_exam.html', {
        'exam': exam,
        'questions': questions,
        'time_left_seconds': time_left
    })


@login_required
def teacher_exams(request):
    # Only teachers (staff or role based) should access
    # I'll allow course.teacher check elsewhere; here show all teacher's exams
    courses = Course.objects.filter(teacher=request.user)
    exams = Exam.objects.filter(course__in=courses).select_related('course')
    return render(request, 'assessments/teacher_exams.html', {'exams': exams, 'courses': courses})


@login_required
def teacher_course_exams(request, course_id):
    course = get_object_or_404(Course, id=course_id, teacher=request.user)
    exams = course.exams.all()
    return render(request, 'assessments/teacher_course_exams.html', {'course': course, 'exams': exams})


@login_required
def student_progress(request):
    submissions = Submission.objects.filter(student=request.user).select_related('exam__course')
    return render(request, 'assessments/student_progress.html', {'submissions': submissions})
