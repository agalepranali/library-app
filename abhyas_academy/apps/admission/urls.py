"""
URL Configuration for Admission module
"""

from django.urls import path
from . import views

urlpatterns = [
    path('form/', views.AdmissionFormView.as_view(), name='admission_form'),
    path('success/', views.AdmissionSuccessView.as_view(), name='admission_success'),
    path('list/', views.AdmissionListView.as_view(), name='admission_list'),
]
