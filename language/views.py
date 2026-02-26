from django.shortcuts import render
from .models import Language

def language_list(request):
    languages = Language.objects.all()
    return render(request, 'language/language_list.html', {'languages': languages})
