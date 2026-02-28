"""
URL Configuration for Core/Home module
"""

from django.urls import path
from . import views

urlpatterns = [
    # Core pages
    path('', views.HomeView.as_view(), name='home'),
]
