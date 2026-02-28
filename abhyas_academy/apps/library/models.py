"""
Models for Library Management System
"""

from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
import uuid

User = get_user_model()


class LibraryBook(models.Model):
    """
    Library book catalog
    """
    
    BOOK_STATUS = [
        ('available', 'Available'),
        ('issued', 'Issued'),
        ('reserved', 'Reserved'),
        ('damaged', 'Damaged'),
        ('lost', 'Lost'),
        ('maintenance', 'Under Maintenance'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    book_code = models.CharField(max_length=50, unique=True)
    title = models.CharField(max_length=300)
    accession_number = models.CharField(max_length=100, unique=True)
    isbn = models.CharField(max_length=20, blank=True, null=True)
    subject = models.ForeignKey('academics.Subject', on_delete=models.SET_NULL, null=True, blank=True)
    author = models.CharField(max_length=300)
    publisher = models.CharField(max_length=300)
    publication_year = models.IntegerField(blank=True, null=True)
    
    # Inventory
    total_copies = models.IntegerField(default=1)
    available_copies = models.IntegerField(default=1)
    
    # Description
    description = models.TextField(blank=True, null=True)
    keywords = models.CharField(max_length=500, blank=True, null=True, help_text="Comma-separated keywords")
    
    # Physical details
    pages = models.IntegerField(blank=True, null=True)
    language = models.CharField(max_length=50, default='English')
    format = models.CharField(max_length=50, blank=True, null=True)
    
    # Acquisition
    acquisition_date = models.DateField()
    cost = models.DecimalField(max_digits=10, decimal_places=2)
    vendor = models.CharField(max_length=200, blank=True, null=True)
    
    # Status and management
    is_active = models.BooleanField(default=True)
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'library_books'
        ordering = ['title']
        indexes = [
            models.Index(fields=['book_code']),
            models.Index(fields=['subject']),
        ]
    
    def __str__(self):
        return self.title
    
    def get_available_count(self):
        """Get current count of available copies"""
        issued_count = BookIssue.objects.filter(
            book=self,
            return_date__isnull=True
        ).count()
        return self.total_copies - issued_count


class BookIssue(models.Model):
    """
    Track book issuance and returns
    """
    
    ISSUE_STATUS = [
        ('issued', 'Issued'),
        ('returned', 'Returned'),
        ('overdue', 'Overdue'),
        ('lost', 'Lost'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    book = models.ForeignKey(LibraryBook, on_delete=models.CASCADE, related_name='issues')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='book_issues', limit_choices_to={'role': 'student'})
    issue_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()
    return_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=ISSUE_STATUS, default='issued')
    
    # Fine tracking
    fine_per_day = models.DecimalField(max_digits=10, decimal_places=2, default=5)
    fine_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fine_paid = models.BooleanField(default=False)
    
    # Notes
    issue_notes = models.TextField(blank=True, null=True)
    return_notes = models.TextField(blank=True, null=True)
    
    # Tracking
    issued_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='issued_books')
    received_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='received_books')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'book_issues'
        ordering = ['-issue_date']
        verbose_name_plural = 'Book Issues'
    
    def __str__(self):
        return f"{self.book.title} - {self.student.username}"
    
    def is_overdue(self):
        """Check if book is overdue"""
        if self.return_date is None:
            return timezone.now().date() > self.due_date
        return self.return_date > self.due_date
    
    def calculate_fine(self):
        """Calculate fine for overdue book"""
        if self.is_overdue():
            days_overdue = (self.return_date or timezone.now().date()) - self.due_date
            self.fine_amount = days_overdue.days * self.fine_per_day
            self.status = 'overdue'


class DigitalResource(models.Model):
    """
    Digital resources (PDFs, e-books, videos, etc.)
    """
    
    RESOURCE_TYPE = [
        ('pdf', 'PDF Document'),
        ('ebook', 'E-Book'),
        ('video', 'Video Tutorial'),
        ('audio', 'Audio Lecture'),
        ('link', 'External Link'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=300)
    resource_type = models.CharField(max_length=20, choices=RESOURCE_TYPE)
    subject = models.ForeignKey('academics.Subject', on_delete=models.SET_NULL, null=True, blank=True)
    description = models.TextField(blank=True, null=True)
    
    # Content
    file = models.FileField(upload_to='digital_resources/', blank=True, null=True)
    external_link = models.URLField(blank=True, null=True)
    
    # Access control
    is_published = models.BooleanField(default=False)
    access_roles = models.CharField(max_length=100, default='student,teacher', help_text="Comma-separated roles")
    
    # Statistics
    download_count = models.IntegerField(default=0)
    view_count = models.IntegerField(default=0)
    
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'digital_resources'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class LibrarySeat(models.Model):
    """
    Library seat management and availability tracking
    """
    
    SEAT_TYPE = [
        ('individual', 'Individual Study'),
        ('group', 'Group Study'),
        ('reading', 'Reading Room'),
        ('discussion', 'Discussion Room'),
        ('computer_lab', 'Computer Lab'),
    ]
    
    SEAT_STATUS = [
        ('available', 'Available'),
        ('occupied', 'Occupied'),
        ('reserved', 'Reserved'),
        ('maintenance', 'Under Maintenance'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    seat_number = models.CharField(max_length=50, unique=True)
    area = models.CharField(max_length=100, help_text="e.g., Floor 2, Section A")
    seat_type = models.CharField(max_length=20, choices=SEAT_TYPE)
    capacity = models.IntegerField(default=1)
    
    current_occupant = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'role': 'student'})
    occupancy_start = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=SEAT_STATUS, default='available')
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'library_seats'
        ordering = ['seat_number']
    
    def __str__(self):
        return f"Seat {self.seat_number} ({self.seat_type})"
    
    def release_seat(self):
        """Release the seat from current occupant"""
        self.current_occupant = None
        self.occupancy_start = None
        self.status = 'available'
        self.save()


class LibraryMembership(models.Model):
    """
    Library membership linked to student admission
    """
    
    MEMBERSHIP_TYPE = [
        ('free', 'Free (with admission)'),
        ('premium', 'Premium'),
        ('trial', 'Trial (2 days)'),
    ]
    
    MEMBERSHIP_STATUS = [
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('suspended', 'Suspended'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.OneToOneField(User, on_delete=models.CASCADE, related_name='library_membership', limit_choices_to={'role': 'student'})
    membership_type = models.CharField(max_length=20, choices=MEMBERSHIP_TYPE, default='free')
    status = models.CharField(max_length=20, choices=MEMBERSHIP_STATUS, default='active')
    
    membership_number = models.CharField(max_length=100, unique=True)
    issued_date = models.DateField(auto_now_add=True)
    expiry_date = models.DateField()
    
    books_borrowed_limit = models.IntegerField(default=5)
    books_currently_borrowed = models.IntegerField(default=0)
    
    total_fines = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fines_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'library_memberships'
    
    def __str__(self):
        return f"{self.student.username} - Membership #{self.membership_number}"
    
    def is_active_membership(self):
        """Check if membership is currently valid"""
        return self.status == 'active' and timezone.now().date() <= self.expiry_date
