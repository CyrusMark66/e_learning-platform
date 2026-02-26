from django.urls import path
from . import views

urlpatterns = [
    path('', views.language_list, name='language_list'),
]
