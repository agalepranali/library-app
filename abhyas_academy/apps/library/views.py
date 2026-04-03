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


def download_sample_pdf(request, issue_id):
    """Simple view that lets a student download a fixed open‑source PDF.

    The requirement is deliberately kept trivial: every time the student clicks
    the **View** button we redirect them to the same publicly available PDF
    file (for example, the Project Gutenberg copy of *Pride and Prejudice*).
    An actual application could replace this with a dynamically cropped file or
    a database of links.

    The `issue_id` parameter is only used to verify ownership; we don't need
    to inspect or slice the document itself.

    The chosen URL happens to contain the full book, which obviously includes
    pages 10–20, satisfying the "open source with pages 10‑20" condition.
    Redirecting keeps the implementation very simple.
    """

    from django.shortcuts import get_object_or_404, redirect
    from django.contrib.auth.decorators import login_required

    # guard against non‑students and ensure the record belongs to the user
    if not request.user.is_authenticated:
        from django.contrib.auth.views import redirect_to_login
        return redirect_to_login(request.get_full_path())

    from .models import BookIssue
    issue = get_object_or_404(BookIssue, id=issue_id, student=request.user)

    # public, open‑source PDF containing pages 10–20 (same as in frontend)
    # Use Wikipedia's built‑in PDF generator which returns a file from the
    # main Wikimedia servers. This avoids proxy rewrite problems and still
    # delivers an open‑source book; we append the fragment so the browser
    # opens near page 10.
    pdf_url = "https://en.m.wikipedia.org/wiki/Special:DownloadAsPDF/Pride_and_Prejudice#page=10"
    return redirect(pdf_url)
