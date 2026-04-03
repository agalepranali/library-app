from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.library.models import LibraryBook, BookIssue
from datetime import date, timedelta

User = get_user_model()


class LibraryViewsTest(TestCase):
    """Basic tests for library-related views."""

    def setUp(self):
        self.client = Client()
        self.student = User.objects.create_user(
            username='stud1',
            email='stud1@example.com',
            password='password123',
            role='student'
        )
        # a minimal book record
        self.book = LibraryBook.objects.create(
            book_code='B001',
            title='Test Book',
            accession_number='ACC001',
            author='Author',
            acquisition_date=date.today(),
            cost=100,
            total_copies=1,
            available_copies=1,
        )
        self.issue = BookIssue.objects.create(
            book=self.book,
            student=self.student,
            due_date=date.today() + timedelta(days=7)
        )

    def test_student_books_page(self):
        self.client.login(username='stud1', password='password123')
        response = self.client.get(reverse('student_books'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Book')

    def test_download_sample_pdf_redirects(self):
        self.client.login(username='stud1', password='password123')
        url = reverse('view_book_pdf', args=[str(self.issue.id)])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        # the redirect target should be our fixed Gutenberg file
        self.assertIn('wikipedia.org', response['Location'])

    def test_download_sample_pdf_permission(self):
        # another user should not access the same link
        other = User.objects.create_user(
            username='other',
            email='other@example.com',
            password='password123',
            role='student'
        )
        self.client.login(username='other', password='password123')
        url = reverse('view_book_pdf', args=[str(self.issue.id)])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)
