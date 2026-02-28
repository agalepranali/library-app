"""
Views for Academics module
"""

from django.shortcuts import render
from django.views.generic import TemplateView, ListView, DetailView
from .models import Course, Subject, Faculty, TestResult


class CourseListView(ListView):
    """
    List all courses
    """
    model = Course
    template_name = 'academics/courses.html'
    context_object_name = 'courses'
    paginate_by = 10
    
    def get_queryset(self):
        return Course.objects.filter(is_active=True)


class CourseDetailView(DetailView):
    """
    Course detail page with faculty and subjects
    """
    model = Course
    template_name = 'academics/course_detail.html'
    context_object_name = 'course'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        course = self.get_object()
        context['subjects'] = course.subjects.all()
        context['faculty'] = course.faculty_members.all()
        return context


class StudentResultsView(TemplateView):
    """
    View student test results
    """
    template_name = 'academics/results.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['results'] = TestResult.objects.filter(
                student=self.request.user
            ).order_by('-test_date')
        return context
