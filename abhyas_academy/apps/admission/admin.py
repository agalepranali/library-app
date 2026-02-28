"""
Admin configuration for Admission module
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import Admission, AdmissionPayment, AdmissionExport, Feedback, Announcement


@admin.register(Admission)
class AdmissionAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'student', 'course', 'status', 'admission_date', 'registration_paid')
    list_filter = ('status', 'admission_type', 'admission_date', 'course')
    search_fields = ('student_id', 'student__username', 'student__email', 'email_address')
    
    fieldsets = (
        ('Student Information', {
            'fields': ('student', 'parent', 'student_id', 'admission_number', 'admission_type')
        }),
        ('Personal Details', {
            'fields': ('date_of_birth', 'gender', 'contact_number', 'email_address')
        }),
        ('Address', {
            'fields': ('permanent_address', 'current_address', 'city', 'state', 'country', 'pincode')
        }),
        ('Education', {
            'fields': ('course', 'previous_school', 'previous_board', 'previous_grade_percentage')
        }),
        ('Documents', {
            'fields': ('birth_certificate', 'previous_marksheet', 'transfer_certificate', 'identity_proof', 'address_proof', 'photograph'),
            'classes': ('collapse',)
        }),
        ('Admission Status', {
            'fields': ('status', 'approved_by', 'approval_date', 'rejection_reason')
        }),
        ('Trial Period', {
            'fields': ('trial_start_date', 'trial_end_date', 'trial_converted'),
            'classes': ('collapse',)
        }),
        ('Payment', {
            'fields': ('total_fee', 'registration_fee', 'registration_paid', 'registration_payment_date')
        }),
        ('Additional', {
            'fields': ('special_requirements', 'parent_name', 'parent_contact', 'parent_email'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('student_id', 'admission_number', 'created_at', 'updated_at')
    
    def approve_admission(self, request, queryset):
        queryset.update(status='approved')
    approve_admission.short_description = "Approve selected admissions"
    
    def reject_admission(self, request, queryset):
        queryset.update(status='rejected')
    reject_admission.short_description = "Reject selected admissions"
    
    actions = ['approve_admission', 'reject_admission']


@admin.register(AdmissionPayment)
class AdmissionPaymentAdmin(admin.ModelAdmin):
    list_display = ('admission', 'amount', 'payment_status', 'payment_method', 'due_date')
    list_filter = ('payment_status', 'payment_method', 'due_date')
    search_fields = ('admission__student__username', 'transaction_id')


@admin.register(AdmissionExport)
class AdmissionExportAdmin(admin.ModelAdmin):
    list_display = ('export_date', 'exported_by', 'export_format', 'record_count')
    list_filter = ('export_format', 'export_date')
    readonly_fields = ('export_date',)


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('title', 'feedback_type', 'rating', 'status', 'created_at')
    list_filter = ('feedback_type', 'status', 'rating', 'created_at')
    search_fields = ('title', 'description', 'submitted_by__username')


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'announcement_type', 'publish_date', 'is_published', 'is_pinned')
    list_filter = ('announcement_type', 'is_published', 'is_pinned', 'publish_date')
    search_fields = ('title', 'description')
