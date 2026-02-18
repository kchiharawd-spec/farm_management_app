# harvest/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.harvest_dashboard, name='harvest_dashboard'),
    path('record/create/', views.harvest_record_create, name='harvest_record_create'),
]