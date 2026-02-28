"""
Admin configuration for Payment module
"""

from django.contrib import admin
from .models import Payment, PaymentReceipt, FeeInstallment, PaymentReminder


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('reference_id', 'student', 'payment_type', 'amount', 'status', 'created_at')
    list_filter = ('payment_type', 'status', 'payment_method', 'created_at')
    search_fields = ('student__username', 'reference_id', 'razorpay_payment_id')
    readonly_fields = ('reference_id', 'created_at', 'updated_at', 'razorpay_signature')
    
    fieldsets = (
        ('Payment Information', {'fields': ('student', 'payment_type', 'reference_id', 'description')}),
        ('Amount', {'fields': ('amount', 'currency')}),
        ('Status', {'fields': ('status', 'payment_method', 'due_date')}),
        ('Payment Gateway', {'fields': ('razorpay_payment_id', 'razorpay_order_id', 'razorpay_signature')}),
        ('Dates', {'fields': ('initiated_at', 'completed_at')}),
    )


@admin.register(PaymentReceipt)
class PaymentReceiptAdmin(admin.ModelAdmin):
    list_display = ('receipt_number', 'payment', 'paid_amount', 'payment_method', 'receipt_date')
    list_filter = ('receipt_date', 'payment_method')
    search_fields = ('receipt_number', 'payment__reference_id')
    readonly_fields = ('receipt_date', 'receipt_time')


@admin.register(FeeInstallment)
class FeeInstallmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'installment_number', 'amount', 'amount_paid', 'status', 'due_date')
    list_filter = ('status', 'due_date')
    search_fields = ('student__username',)
    filter_horizontal = ('payments',)


@admin.register(PaymentReminder)
class PaymentReminderAdmin(admin.ModelAdmin):
    list_display = ('payment', 'reminder_type', 'scheduled_time', 'status', 'email_sent', 'sms_sent')
    list_filter = ('reminder_type', 'status', 'scheduled_time')
    readonly_fields = ('sent_time',)
