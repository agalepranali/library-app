"""
Models for Payment Processing
"""

from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import uuid

User = get_user_model()


class Payment(models.Model):
    """
    General payment tracking for all types of payments
    """
    
    PAYMENT_TYPE = [
        ('admission_fee', 'Admission Fee'),
        ('course_fee', 'Course Fee'),
        ('monthly_installment', 'Monthly Installment'),
        ('library_fine', 'Library Fine'),
        ('exam_fee', 'Exam Fee'),
        ('registration', 'Registration Fee'),
    ]
    
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('initiated', 'Payment Initiated'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]
    
    PAYMENT_METHOD = [
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('net_banking', 'Net Banking'),
        ('upi', 'UPI'),
        ('wallet', 'Digital Wallet'),
        ('cash', 'Cash'),
        ('cheque', 'Cheque'),
        ('bank_transfer', 'Bank Transfer'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments', limit_choices_to={'role': 'student'})
    payment_type = models.CharField(max_length=50, choices=PAYMENT_TYPE)
    
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    reference_id = models.CharField(max_length=100, unique=True)
    
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    payment_method = models.CharField(max_length=50, choices=PAYMENT_METHOD, blank=True, null=True)
    
    # Payment gateway details
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True, unique=True)
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_signature = models.CharField(max_length=200, blank=True, null=True)
    
    # Dates
    initiated_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    due_date = models.DateField(blank=True, null=True)
    
    # Additional info
    description = models.CharField(max_length=300, blank=True, null=True)
    receipt_url = models.URLField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']
        verbose_name_plural = 'Payments'
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['razorpay_payment_id']),
        ]
    
    def __str__(self):
        return f"{self.student.username} - ₹{self.amount} ({self.get_status_display()})"
    
    def is_overdue(self):
        """Check if payment is overdue"""
        if self.due_date and self.status in ['pending', 'initiated']:
            return timezone.now().date() > self.due_date
        return False


class PaymentReceipt(models.Model):
    """
    Generate and store payment receipts
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payment = models.OneToOneField(Payment, on_delete=models.CASCADE, related_name='receipt')
    receipt_number = models.CharField(max_length=50, unique=True)
    receipt_date = models.DateField(auto_now_add=True)
    receipt_time = models.TimeField(auto_now_add=True)
    
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=50)
    transaction_id = models.CharField(max_length=100)
    
    receipt_pdf = models.FileField(upload_to='receipts/', null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'payment_receipts'
        ordering = ['-receipt_date']
    
    def __str__(self):
        return f"Receipt #{self.receipt_number}"


class FeeInstallment(models.Model):
    """
    Track fee installments for courses
    """
    
    INSTALLMENT_STATUS = [
        ('pending', 'Pending'),
        ('partial', 'Partially Paid'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
        ('waived', 'Waived'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='installments', limit_choices_to={'role': 'student'})
    admission = models.ForeignKey('admission.Admission', on_delete=models.CASCADE, related_name='installments', null=True, blank=True)
    
    installment_number = models.IntegerField()
    due_date = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=INSTALLMENT_STATUS, default='pending')
    
    # Related payments
    payments = models.ManyToManyField(Payment, related_name='installments', blank=True)
    
    description = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'fee_installments'
        ordering = ['student', 'installment_number']
        unique_together = ['student', 'installment_number']
    
    def __str__(self):
        return f"{self.student.username} - Installment #{self.installment_number}"
    
    def is_overdue(self):
        """Check if installment is overdue"""
        if self.status not in ['paid', 'waived']:
            return timezone.now().date() > self.due_date
        return False


class PaymentReminder(models.Model):
    """
    Send payment reminders to students
    """
    
    REMINDER_STATUS = [
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='reminders')
    reminder_type = models.CharField(max_length=20, choices=[
        ('1_day_before', '1 Day Before'),
        ('due_date', 'Due Date'),
        ('1_day_after', '1 Day After'),
        ('7_days_after', '7 Days After'),
    ])
    
    scheduled_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=REMINDER_STATUS, default='pending')
    sent_time = models.DateTimeField(blank=True, null=True)
    
    email_sent = models.BooleanField(default=False)
    sms_sent = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'payment_reminders'
        ordering = ['-scheduled_time']
    
    def __str__(self):
        return f"Reminder for {self.payment.student.username}"
