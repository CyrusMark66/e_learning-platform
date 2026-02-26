from django.db import models
from django.contrib.auth.models import User
from courses.models import Course
from django.utils import timezone
from datetime import timedelta

class Exam(models.Model):
    EXAM_TYPE_CHOICES = [
        ('MCQ', 'Multiple Choice'),
        ('CODING', 'Coding Task'),
    ]

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='exams')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    exam_type = models.CharField(max_length=10, choices=EXAM_TYPE_CHOICES)
    total_marks = models.PositiveIntegerField()
    duration_minutes = models.PositiveIntegerField(default=60)
    start_time = models.DateTimeField(null=True, blank=True, help_text="When the exam becomes available")
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return f"{self.title} ({self.course.title})"

    @property
    def has_started(self):
        if not self.start_time:
            return True  # treat unscheduled exams as immediately available
        return timezone.now() >= self.start_time
       

    def end_time(self):
        """Calculate the end time based on start_time and duration."""
        if not self.start_time:
            return None
        return self.start_time + timedelta(minutes=self.duration_minutes)

    @property
    def has_ended(self):
        if not self.start_time:
            return False
        return timezone.now() >= self.start_time + timedelta(minutes=self.duration_minutes)

    def time_left_seconds(self):
        """Return remaining seconds until exam ends, or None if no start_time."""
        et = self.end_time()
        if not et:
            return None
        delta = et - timezone.now()
        return max(int(delta.total_seconds()), 0)
class Question(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    option_a = models.CharField(max_length=255, blank=True, null=True)
    option_b = models.CharField(max_length=255, blank=True, null=True)
    option_c = models.CharField(max_length=255, blank=True, null=True)
    option_d = models.CharField(max_length=255, blank=True, null=True)
    correct_option = models.CharField(max_length=1, choices=[('A','A'),('B','B'),('C','C'),('D','D')], blank=True, null=True)
    marks = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"Q: {self.text[:30]}..."


class Submission(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submissions')
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='submissions')
    answers = models.JSONField(blank=True, null=True)  # For MCQs: {question_id: "A"}
    coding_file = models.FileField(upload_to='coding_submissions/', blank=True, null=True)
    marks_obtained = models.FloatField(blank=True, null=True)
    graded = models.BooleanField(default=False)
    feedback = models.TextField(blank=True, null=True)
    submitted_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'exam')


class StudentProgress(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    marks_obtained = models.FloatField()
    completed_on = models.DateTimeField(auto_now_add=True)
