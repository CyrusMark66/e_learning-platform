from django.db import models
from django.contrib.auth.models import User
from courses.models import Course


class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    week_number = models.PositiveIntegerField()
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['week_number']

    def __str__(self):
        return f"{self.course.title} - Week {self.week_number}: {self.title}"


class LessonMaterial(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='materials')
    title = models.CharField(max_length=255)
    external_link = models.URLField(blank=True, null=True)
    file = models.FileField(upload_to='lesson_materials/', blank=True, null=True)

    def __str__(self):
        return f"{self.lesson.title} - {self.title}"


class Announcement(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='announcements')
    title = models.CharField(max_length=255)
    content = models.TextField()
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return f"{self.title} ({self.lesson.course.title})"
