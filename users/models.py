from django.db import models
from django.contrib.auth.models import User
from language.models import Language
from courses.models import Course

# Extend user with Profile
class Profile(models.Model):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('teacher', 'Teacher'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    bio = models.TextField(blank=True, null=True)
    experience = models.CharField(max_length=100, blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    languages = models.ManyToManyField(Language, blank=True)
    enrolled_courses = models.ManyToManyField(Course, blank=True, related_name='students')

    def __str__(self):
        return f"{self.user.username} ({self.role})"
