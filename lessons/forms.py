from django import forms
from .models import Lesson, LessonMaterial, Announcement

class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['course', 'title', 'description', 'week_number']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            # Filter only the teacher’s courses
            self.fields['course'].queryset = user.course_set.all()

class LessonMaterialForm(forms.ModelForm):
    class Meta:
        model = LessonMaterial
        fields = ['lesson', 'title', 'external_link', 'file']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            # Limit to lessons belonging to teacher's courses
            self.fields['lesson'].queryset = Lesson.objects.filter(course__teacher=user)
class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['lesson', 'title', 'content']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['lesson'].queryset = Lesson.objects.filter(course__teacher=user)
