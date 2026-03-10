"""
REST API Views for Library
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone
from datetime import timedelta
from .models import LibraryBook, BookIssue


class BookListAPIView(APIView):
    """
    GET  /api/library/books/?search=<query>&page=<n>
    POST /api/library/books/ - Create new book (Admin/Librarian)
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        search = request.query_params.get('search', '')
        books = LibraryBook.objects.filter(is_active=True)
        if search:
            books = books.filter(title__icontains=search) | \
                    books.filter(author__icontains=search) | \
                    books.filter(book_code__icontains=search)

        data = []
        for b in books[:50]:
            data.append({
                'id': str(b.id),
                'book_code': b.book_code,
                'title': b.title,
                'author': b.author,
                'publisher': b.publisher,
                'publication_year': b.publication_year,
                'total_copies': b.total_copies,
                'available_copies': b.available_copies,
                'language': b.language,
                'description': b.description,
            })
        return Response(data)

    def post(self, request):
        user = request.user
        role = getattr(user, 'role', 'student')
        if role not in ('admin', 'librarian') and not user.is_staff:
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        data = request.data
        try:
            book = LibraryBook.objects.create(
                book_code=data.get('book_code'),
                title=data.get('title'),
                author=data.get('author'),
                publisher=data.get('publisher', ''),
                isbn=data.get('isbn', ''),
                publication_year=data.get('publication_year'),
                total_copies=data.get('total_copies', 1),
                available_copies=data.get('total_copies', 1),
                language=data.get('language', 'English'),
                description=data.get('description', ''),
                pages=data.get('pages', 0),
                cost=data.get('cost', 0.00),
                is_active=True
            )
            return Response({
                'message': 'Book added successfully.',
                'id': str(book.id),
                'title': book.title
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class BookDetailAPIView(APIView):
    """
    GET    /api/library/books/<id>/
    PATCH  /api/library/books/<id>/ - Update book (Admin/Librarian)
    DELETE /api/library/books/<id>/ - Delete book (Admin/Librarian)
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, book_id):
        book = get_object_or_404(LibraryBook, id=book_id)
        return Response({
            'id': str(book.id),
            'book_code': book.book_code,
            'title': book.title,
            'author': book.author,
            'publisher': book.publisher,
            'isbn': book.isbn,
            'publication_year': book.publication_year,
            'total_copies': book.total_copies,
            'available_copies': book.available_copies,
            'language': book.language,
            'description': book.description,
            'pages': book.pages,
            'cost': str(book.cost),
            'is_active': book.is_active,
        })

    def patch(self, request, book_id):
        user = request.user
        role = getattr(user, 'role', 'student')
        if role not in ('admin', 'librarian') and not user.is_staff:
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        book = get_object_or_404(LibraryBook, id=book_id)
        data = request.data

        fields = ['book_code', 'title', 'author', 'publisher', 'isbn', 'publication_year', 
                  'total_copies', 'language', 'description', 'pages', 'cost', 'is_active']
        for field in fields:
            if field in data:
                setattr(book, field, data[field])
        
        book.save()
        return Response({'message': 'Book updated successfully.', 'id': str(book.id)})

    def delete(self, request, book_id):
        user = request.user
        role = getattr(user, 'role', 'student')
        if role not in ('admin', 'librarian') and not user.is_staff:
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        book = get_object_or_404(LibraryBook, id=book_id)
        book.delete()
        return Response({'message': 'Book deleted successfully.'})


class BookIssueAPIView(APIView):
    """POST /api/library/books/<id>/issue/"""
    permission_classes = [IsAuthenticated]

    def post(self, request, book_id):
        book = get_object_or_404(LibraryBook, id=book_id)

        if book.available_copies <= 0:
            return Response(
                {'error': 'No copies available.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check if already issued to this student
        existing = BookIssue.objects.filter(
            book=book, student=request.user, return_date__isnull=True
        ).exists()
        if existing:
            return Response(
                {'error': 'You already have this book issued.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        issue = BookIssue.objects.create(
            book=book,
            student=request.user,
            due_date=timezone.now().date() + timedelta(days=14),
            issued_by=request.user,
        )
        book.available_copies -= 1
        book.save()

        return Response({
            'message': 'Book issued successfully.',
            'due_date': issue.due_date,
            'issue_id': str(issue.id),
        })


class BookReturnAPIView(APIView):
    """POST /api/library/books/<id>/return/"""
    permission_classes = [IsAuthenticated]

    def post(self, request, book_id):
        book = get_object_or_404(LibraryBook, id=book_id)

        try:
            issue = BookIssue.objects.get(
                book=book, student=request.user, return_date__isnull=True
            )
        except BookIssue.DoesNotExist:
            return Response(
                {'error': 'No active issue found for this book.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        issue.return_date = timezone.now().date()
        issue.status = 'returned'
        issue.calculate_fine()
        issue.save()

        book.available_copies += 1
        book.save()

        return Response({
            'message': 'Book returned successfully.',
            'fine_amount': str(issue.fine_amount),
        })


class MyBooksAPIView(APIView):
    """GET /api/library/my-books/"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        issues = BookIssue.objects.filter(
            student=request.user
        ).select_related('book').order_by('-issue_date')

        data = []
        for i in issues:
            data.append({
                'id': str(i.id),
                'book_id': str(i.book.id),
                'book_title': i.book.title,
                'book_author': i.book.author,
                'issue_date': i.issue_date,
                'due_date': i.due_date,
                'return_date': i.return_date,
                'status': i.status,
                'fine_amount': str(i.fine_amount),
            })
        return Response(data)
