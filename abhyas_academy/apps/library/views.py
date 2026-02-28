"""
Views for Library module
"""

from django.shortcuts import render
from django.views.generic import TemplateView, ListView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import LibraryBook, BookIssue, DigitalResource, LibrarySeat


class BookSearchView(TemplateView):
    """
    Search and browse library books
    """
    template_name = 'library/search.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get('q', '')
        search_type = self.request.GET.get('type', 'title')
        
        books = LibraryBook.objects.filter(is_active=True)
        
        if query:
            if search_type == 'author':
                books = books.filter(author__icontains=query)
            elif search_type == 'subject':
                books = books.filter(subject__name__icontains=query)
            else:  # title
                books = books.filter(title__icontains=query)
        
        context['books'] = books
        context['query'] = query
        return context


class BookDetailView(DetailView):
    """
    Book detail page
    """
    model = LibraryBook
    template_name = 'library/book_detail.html'
    context_object_name = 'book'


class StudentIssuedBooksView(LoginRequiredMixin, TemplateView):
    """
    View student's issued books
    """
    login_url = 'login'
    template_name = 'library/issued_books.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['issued_books'] = BookIssue.objects.filter(
            student=self.request.user,
            status__in=['issued', 'overdue']
        )
        return context


class SeatAvailabilityView(TemplateView):
    """
    Display library seat availability
    """
    template_name = 'library/seats.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['available_seats'] = LibrarySeat.objects.filter(status='available')
        context['total_seats'] = LibrarySeat.objects.filter(is_active=True).count()
        context['occupied_seats'] = LibrarySeat.objects.filter(status='occupied').count()
        return context


class DigitalResourcesView(ListView):
    """
    View digital resources
    """
    model = DigitalResource
    template_name = 'library/digital_resources.html'
    context_object_name = 'resources'
    paginate_by = 20
    
    def get_queryset(self):
        return DigitalResource.objects.filter(is_published=True).order_by('-created_at')
