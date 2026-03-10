"""
Models for Admission System
"""

from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import uuid

User = get_user_model()


class Admission(models.Model):
    """
    Student admission records and information
    """
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('dropped', 'Dropped'),
    ]
    
    ADMISSION_TYPE = [
        ('regular', 'Regular'),
        ('trial', 'Free Trial (2 days)'),
        ('transfer', 'Transfer'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.OneToOneField(User, on_delete=models.CASCADE, related_name='admission', limit_choices_to={'role': 'student'})
    parent = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='children_admissions', limit_choices_to={'role': 'parent'})
    admission_type = models.CharField(max_length=20, choices=ADMISSION_TYPE, default='regular')
    
    # Admission details
    course = models.ForeignKey('academics.Course', on_delete=models.SET_NULL, null=True)
    admission_date = models.DateField(auto_now_add=True)
    admission_number = models.CharField(max_length=50, unique=True)
    # renamed student_id to admission_student_id to avoid clash with OneToOneField
    admission_student_id = models.CharField(max_length=50, unique=True, verbose_name="student ID")  # Format: ABY2026XXX
    
    # Personal information
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=1, choices=[('M', 'Male'), ('F', 'Female'), ('O', 'Other')])
    contact_number = models.CharField(max_length=15)
    email_address = models.EmailField()
    
    # Address information
    permanent_address = models.TextField()
    current_address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default='India')
    pincode = models.CharField(max_length=10)
    
    # Previous education
    previous_school = models.CharField(max_length=300)
    previous_board = models.CharField(max_length=100, blank=True, null=True)
    previous_grade_percentage = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    
    # Documents
    birth_certificate = models.FileField(upload_to='admissions/documents/', blank=True, null=True)
    previous_marksheet = models.FileField(upload_to='admissions/documents/', blank=True, null=True)
    transfer_certificate = models.FileField(upload_to='admissions/documents/', blank=True, null=True)
    identity_proof = models.FileField(upload_to='admissions/documents/', blank=True, null=True)
    address_proof = models.FileField(upload_to='admissions/documents/', blank=True, null=True)
    photograph = models.ImageField(upload_to='admissions/photos/', blank=True, null=True)
    
    # Administrative
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_admissions')
    approval_date = models.DateTimeField(blank=True, null=True)
    rejection_reason = models.TextField(blank=True, null=True)
    
    # Trial period
    trial_start_date = models.DateField(blank=True, null=True)
    trial_end_date = models.DateField(blank=True, null=True)
    trial_converted = models.BooleanField(default=False)
    
    # Payment details
    total_fee = models.DecimalField(max_digits=10, decimal_places=2)
    registration_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    registration_paid = models.BooleanField(default=False)
    registration_payment_date = models.DateField(blank=True, null=True)
    
    # Additional info
    special_requirements = models.TextField(blank=True, null=True)
    parent_name = models.CharField(max_length=200, blank=True, null=True)
    parent_contact = models.CharField(max_length=15, blank=True, null=True)
    parent_email = models.EmailField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'admissions'
        ordering = ['-admission_date']
        verbose_name_plural = 'Admissions'
        indexes = [
            models.Index(fields=['admission_student_id']),
            models.Index(fields=['status']),
            models.Index(fields=['admission_date']),
        ]
    
    def __str__(self):
        return f"{self.student.username} - {self.admission_number}"
    
    def is_active_trial(self):
        if self.admission_type == 'trial' and self.trial_start_date:
            return timezone.now().date() <= self.trial_end_date
        return False


class AdmissionPayment(models.Model):
    """
    Track admission-related payments and fees
    """
    
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    
    PAYMENT_METHOD = [
        ('online', 'Online Payment'),
        ('cheque', 'Cheque'),
        ('cash', 'Cash'),
        ('bank_transfer', 'Bank Transfer'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    admission = models.ForeignKey(Admission, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    description = models.CharField(max_length=300, blank=True, null=True)
    
    # Payment gateway details
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)
    
    payment_date = models.DateField(blank=True, null=True)
    due_date = models.DateField()
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'admission_payments'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.admission.student.username} - ₹{self.amount}"


class AdmissionExport(models.Model):
    """
    Track admission data exports for auditing
    """
    
    EXPORT_FORMAT = [
        ('csv', 'CSV'),
        ('xlsx', 'Excel'),
        ('pdf', 'PDF'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    exported_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    export_format = models.CharField(max_length=10, choices=EXPORT_FORMAT)
    filename = models.CharField(max_length=300)
    file_path = models.FileField(upload_to='exports/admissions/', null=True, blank=True)
    record_count = models.IntegerField()
    filters_applied = models.JSONField(default=dict, blank=True)
    export_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'admission_exports'
        ordering = ['-export_date']
    
    def __str__(self):
        return f"Export - {self.export_date.strftime('%Y-%m-%d %H:%M')}"


class Feedback(models.Model):
    """
    Student and parent feedback system
    """
    
    FEEDBACK_TYPE = [
        ('general', 'General Feedback'),
        ('course', 'Course Feedback'),
        ('faculty', 'Faculty Feedback'),
        ('facility', 'Facility Feedback'),
        ('complaint', 'Complaint'),
        ('suggestion', 'Suggestion'),
    ]
    
    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    submitted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    feedback_type = models.CharField(max_length=20, choices=FEEDBACK_TYPE)
    rating = models.IntegerField(choices=RATING_CHOICES)
    title = models.CharField(max_length=300)
    description = models.TextField()
    attachment = models.FileField(upload_to='feedback/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=[
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ], default='open')
    response = models.TextField(blank=True, null=True)
    responded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='responded_feedback')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'feedback'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.feedback_type} - {self.title}"


class Announcement(models.Model):
    """
    Academy announcements and news
    """
    
    ANNOUNCEMENT_TYPE = [
        ('general', 'General Announcement'),
        ('holiday', 'Holiday Notice'),
        ('exam', 'Exam Notice'),
        ('event', 'Event Announcement'),
        ('maintenance', 'Maintenance Notice'),
        ('urgent', 'Urgent Notice'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=300)
    announcement_type = models.CharField(max_length=20, choices=ANNOUNCEMENT_TYPE)
    description = models.TextField()
    image = models.ImageField(upload_to='announcements/', blank=True, null=True)
    attachment = models.FileField(upload_to='announcements/', blank=True, null=True)
    
    targeted_to = models.ManyToManyField('academics.Course', blank=True)
    published_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    publish_date = models.DateField(auto_now_add=True)
    expiry_date = models.DateField(blank=True, null=True)
    is_published = models.BooleanField(default=False)
    is_pinned = models.BooleanField(default=False, help_text="Display on top")
    
    view_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'announcements'
        ordering = ['-is_pinned', '-publish_date']
    
    def __str__(self):
        return self.title
