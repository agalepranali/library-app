"""
Admin configuration for Core module
"""

from django.contrib import admin
from .models import AcademySettings, Gallery, LibraryAbout, LibraryFacility, Contact, FeatureRequest


@admin.register(AcademySettings)
class AcademySettingsAdmin(admin.ModelAdmin):
    list_display = ('academy_name', 'email', 'phone', 'current_academic_year')
    fieldsets = (
        ('Basic Information', {
            'fields': ('academy_name', 'tagline', 'logo', 'favicon')
        }),
        ('Contact Details', {
            'fields': ('email', 'phone', 'address', 'city', 'state', 'pincode')
        }),
        ('Social Media', {
            'fields': ('facebook_url', 'twitter_url', 'instagram_url', 'linkedin_url', 'youtube_url'),
            'classes': ('collapse',)
        }),
        ('Academic Information', {
            'fields': ('current_academic_year',)
        }),
        ('About Academy', {
            'fields': ('about', 'mission', 'vision'),
            'classes': ('collapse',)
        }),
        ('Features', {
            'fields': ('enable_online_admission', 'enable_library_module', 'enable_quiz_module', 'enable_payment_gateway'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Gallery)
class GalleryAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'upload_date', 'is_published')
    list_filter = ('category', 'is_published', 'upload_date')
    search_fields = ('title', 'description')
    fieldsets = (
        ('Image Details', {
            'fields': ('title', 'description', 'category', 'image')
        }),
        ('Publishing', {
            'fields': ('is_published', 'display_order')
        }),
    )


@admin.register(LibraryAbout)
class LibraryAboutAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'featured_image')
        }),
        ('Library Details', {
            'fields': ('history', 'mission', 'vision', 'total_books', 'total_seats', 'working_hours', 'facilities')
        }),
        ('Librarian Contact', {
            'fields': ('librarian_name', 'librarian_email', 'librarian_phone')
        }),
    )


@admin.register(LibraryFacility)
class LibraryFacilityAdmin(admin.ModelAdmin):
    list_display = ('name', 'capacity', 'available_count', 'is_active', 'display_order')
    list_filter = ('is_active',)
    fieldsets = (
        ('Facility Details', {
            'fields': ('name', 'description', 'icon', 'image')
        }),
        ('Capacity', {
            'fields': ('capacity', 'available_count')
        }),
        ('Status', {
            'fields': ('is_active', 'display_order')
        }),
    )


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'contact_type', 'status', 'created_at')
    list_filter = ('contact_type', 'status', 'created_at')
    search_fields = ('name', 'email', 'subject')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(FeatureRequest)
class FeatureRequestAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'votes', 'user', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('title', 'description')
    fieldsets = (
        ('Request Details', {
            'fields': ('user', 'title', 'description', 'category')
        }),
        ('Status', {
            'fields': ('status', 'votes', 'approved_by', 'approval_date')
        }),
    )
