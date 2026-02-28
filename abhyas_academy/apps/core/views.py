"""
Views for Core/Home module
"""

from django.shortcuts import render
from django.views import View
from django.views.generic import TemplateView, ListView
from apps.admission.models import Announcement
from apps.core.models import Gallery, LibraryAbout
from apps.academics.models import Course


class HomeView(TemplateView):
    """
    Home page view
    """
    template_name = 'home/index.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['announcements'] = Announcement.objects.filter(
            is_published=True
        ).order_by('-is_pinned', '-publish_date')[:5]
        
        context['gallery'] = Gallery.objects.filter(
            is_published=True
        ).order_by('display_order')[:6]
        
        context['courses_count'] = Course.objects.filter(is_active=True).count()
        
        return context


class ClassesView(TemplateView):
    """
    Classes and Courses listing view
    """
    template_name = 'academics/classes.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['courses'] = Course.objects.filter(is_active=True).select_related()
        return context


class LibraryView(TemplateView):
    """
    Library information view
    """
    template_name = 'library/about.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            context['library_about'] = LibraryAbout.objects.first()
        except:
            context['library_about'] = None
        
        return context
