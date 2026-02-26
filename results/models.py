from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from courses.models import Course

class Result(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    total_score = models.FloatField(default=0)  # percentage
    grade = models.CharField(max_length=20, blank=True)
    eligible_for_certificate = models.BooleanField(default=False)
    teacher_awarded = models.BooleanField(default=False)
    date_completed = models.DateField(null=True, blank=True)

    class Meta:
        unique_together = ('student', 'course')

    def assign_grade(self):
        if self.total_score >= 80:
            self.grade = "Distinction"
        elif self.total_score >= 65:
            self.grade = "Merit"
        elif self.total_score >= 50:
            self.grade = "Pass"
        else:
            self.grade = "Fail"
        return self.grade

    def check_certificate_eligibility(self):
        self.eligible_for_certificate = self.total_score >= 50
        return self.eligible_for_certificate


class Certificate(models.Model):
    result = models.OneToOneField(Result, on_delete=models.CASCADE, related_name='certificate')
    pdf_file = models.FileField(upload_to='certificates/', null=True, blank=True)
    awarded_on = models.DateTimeField(auto_now_add=True)
    verification_code = models.CharField(max_length=64, unique=True)

    def __str__(self):
        return f"Certificate for {self.result.student.get_username()} - {self.result.course.title}"
