from django import forms
from .models import Exam, Question, Submission
from django.utils import timezone

class ExamForm(forms.ModelForm):
    start_time = forms.DateTimeField(required=False, widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}), help_text="Local date/time when exam starts (optional)")

    class Meta:
        model = Exam
        fields = ['title', 'description', 'exam_type', 'total_marks', 'duration_minutes', 'start_time']


class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['text', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_option', 'marks']


class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['answers', 'coding_file']
