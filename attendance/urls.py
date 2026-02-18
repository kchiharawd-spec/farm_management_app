# attendance/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('clock/', views.clock_view, name='clock'),
]