"""
URL Configuration for Library module
"""

from django.urls import path
from . import views

urlpatterns = [
    path('search/', views.BookSearchView.as_view(), name='book_search'),
    path('books/<uuid:pk>/', views.BookDetailView.as_view(), name='book_detail'),
    path('my-books/', views.StudentIssuedBooksView.as_view(), name='student_books'),
    # simple download link; students can only access their own issued records
    path('my-books/view/<uuid:issue_id>/', views.download_sample_pdf, name='view_book_pdf'),
    path('seats/', views.SeatAvailabilityView.as_view(), name='library_seats'),
    path('digital-resources/', views.DigitalResourcesView.as_view(), name='digital_resources'),
]
