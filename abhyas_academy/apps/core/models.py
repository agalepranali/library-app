"""
Models for Core functionality (Home, General settings, etc.)
"""

from django.db import models
from django.contrib.auth import get_user_model
import uuid

User = get_user_model()


class AcademySettings(models.Model):
    """
    General settings for the academy
    """
    
    CURRENT_ACADEMIC_YEAR = [
        ('2025-26', '2025-26'),
        ('2026-27', '2026-27'),
        ('2027-28', '2027-28'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    academy_name = models.CharField(max_length=300, default='Abhyas Academy Akola')
    tagline = models.CharField(max_length=500, blank=True, null=True)
    logo = models.ImageField(upload_to='academy/', blank=True, null=True)
    favicon = models.ImageField(upload_to='academy/', blank=True, null=True)
    
    # Contact information
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    pincode = models.CharField(max_length=10, blank=True, null=True)
    
    # Social links
    facebook_url = models.URLField(blank=True, null=True)
    twitter_url = models.URLField(blank=True, null=True)
    instagram_url = models.URLField(blank=True, null=True)
    linkedin_url = models.URLField(blank=True, null=True)
    youtube_url = models.URLField(blank=True, null=True)
    
    # Academic year
    current_academic_year = models.CharField(max_length=20, choices=CURRENT_ACADEMIC_YEAR, default='2025-26')
    
    # Description
    about = models.TextField(blank=True, null=True)
    mission = models.TextField(blank=True, null=True)
    vision = models.TextField(blank=True, null=True)
    
    # Features
    enable_online_admission = models.BooleanField(default=True)
    enable_library_module = models.BooleanField(default=True)
    enable_quiz_module = models.BooleanField(default=True)
    enable_payment_gateway = models.BooleanField(default=True)
    
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academy_settings'
        verbose_name = 'Academy Settings'
        verbose_name_plural = 'Academy Settings'
    
    def __str__(self):
        return self.academy_name


class Gallery(models.Model):
    """
    Photo gallery for academy events and activities
    """
    
    GALLERY_CATEGORY = [
        ('events', 'Events'),
        ('campus', 'Campus'),
        ('facilities', 'Facilities'),
        ('activities', 'Activities'),
        ('achievements', 'Achievements'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True, null=True)
    category = models.CharField(max_length=50, choices=GALLERY_CATEGORY)
    image = models.ImageField(upload_to='gallery/')
    
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    upload_date = models.DateTimeField(auto_now_add=True)
    
    is_published = models.BooleanField(default=False)
    display_order = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'galleries'
        verbose_name = 'Gallery'
        verbose_name_plural = 'Galleries'
        ordering = ['category', '-upload_date']
    
    def __str__(self):
        return self.title


class LibraryAbout(models.Model):
    """
    Information about the library
    """
    
    FACILITY_CHOICES = [
        ('wifi', 'WiFi Connectivity'),
        ('reading_room', 'Reading Room'),
        ('study_cabin', 'Study Cabin'),
        ('book_lending', 'Book Lending'),
        ('digital_access', 'Digital Access'),
        ('computer_lab', 'Computer Lab'),
        ('research', 'Research Area'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=300, default='Library - Information')
    history = models.TextField(blank=True, null=True)
    mission = models.TextField(blank=True, null=True)
    vision = models.TextField(blank=True, null=True)
    
    total_books = models.IntegerField(default=0)
    total_seats = models.IntegerField(default=100)
    working_hours = models.CharField(max_length=100, blank=True, null=True)
    
    facilities = models.CharField(max_length=500, blank=True, null=True, help_text="Comma-separated facilities")
    
    librarian_name = models.CharField(max_length=200, blank=True, null=True)
    librarian_email = models.EmailField(blank=True, null=True)
    librarian_phone = models.CharField(max_length=15, blank=True, null=True)
    
    featured_image = models.ImageField(upload_to='library/', blank=True, null=True)
    
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'library_about'
        verbose_name = 'Library About'
        verbose_name_plural = 'Library About'
    
    def __str__(self):
        return self.title


class LibraryFacility(models.Model):
    """
    Details about library facilities
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=100, blank=True, null=True, help_text="Bootstrap icon class")
    image = models.ImageField(upload_to='facilities/')
    
    capacity = models.IntegerField(blank=True, null=True)
    available_count = models.IntegerField(blank=True, null=True)
    
    is_active = models.BooleanField(default=True)
    display_order = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'library_facilities'
        ordering = ['display_order']
        verbose_name = 'Library Facility'
        verbose_name_plural = 'Library Facilities'
    
    def __str__(self):
        return self.name


class Contact(models.Model):
    """
    Contact form submissions
    """
    
    CONTACT_TYPE = [
        ('general', 'General Inquiry'),
        ('admission', 'Admission Query'),
        ('support', 'Technical Support'),
        ('feedback', 'Feedback'),
        ('complaint', 'Complaint'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=15, blank=True, null=True)
    contact_type = models.CharField(max_length=20, choices=CONTACT_TYPE)
    subject = models.CharField(max_length=300)
    message = models.TextField()
    
    status = models.CharField(max_length=20, choices=[
        ('new', 'New'),
        ('read', 'Read'),
        ('replied', 'Replied'),
        ('closed', 'Closed'),
    ], default='new')
    
    attachment = models.FileField(upload_to='contact/', blank=True, null=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'contacts'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.subject}"


class FeatureRequest(models.Model):
    """
    Feature requests from users
    """
    
    STATUS_CHOICES = [
        ('new', 'New'),
        ('under_review', 'Under Review'),
        ('planned', 'Planned'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('rejected', 'Rejected'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=300)
    description = models.TextField()
    category = models.CharField(max_length=100, blank=True, null=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    votes = models.IntegerField(default=0)
    
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_features')
    approval_date = models.DateTimeField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'feature_requests'
        ordering = ['-votes', '-created_at']
    
    def __str__(self):
        return self.title
