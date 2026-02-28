"""
Admin configuration for Library module
"""

from django.contrib import admin
from .models import LibraryBook, BookIssue, DigitalResource, LibrarySeat, LibraryMembership


@admin.register(LibraryBook)
class LibraryBookAdmin(admin.ModelAdmin):
    list_display = ('book_code', 'title', 'author', 'total_copies', 'available_copies', 'is_active')
    list_filter = ('is_active', 'publication_year', 'subject')
    search_fields = ('book_code', 'title', 'author', 'isbn')
    fieldsets = (
        ('Book Information', {'fields': ('book_code', 'title', 'isbn', 'subject', 'author', 'publisher')}),
        ('Details', {'fields': ('description', 'keywords', 'pages', 'language', 'format', 'publication_year')}),
        ('Inventory', {'fields': ('total_copies', 'available_copies')}),
        ('Acquisition', {'fields': ('acquisition_date', 'cost', 'vendor')}),
        ('Status', {'fields': ('is_active',)}),
    )


@admin.register(BookIssue)
class BookIssueAdmin(admin.ModelAdmin):
    list_display = ('book', 'student', 'issue_date', 'due_date', 'return_date', 'status')
    list_filter = ('status', 'issue_date', 'due_date')
    search_fields = ('book__title', 'student__username')
    readonly_fields = ('issue_date', 'created_at', 'updated_at')


@admin.register(DigitalResource)
class DigitalResourceAdmin(admin.ModelAdmin):
    list_display = ('title', 'resource_type', 'subject', 'is_published', 'download_count', 'view_count')
    list_filter = ('resource_type', 'is_published', 'subject')
    search_fields = ('title', 'description')


@admin.register(LibrarySeat)
class LibrarySeatAdmin(admin.ModelAdmin):
    list_display = ('seat_number', 'area', 'seat_type', 'status', 'current_occupant')
    list_filter = ('seat_type', 'status', 'area')
    search_fields = ('seat_number', 'area')


@admin.register(LibraryMembership)
class LibraryMembershipAdmin(admin.ModelAdmin):
    list_display = ('membership_number', 'student', 'membership_type', 'status', 'expiry_date')
    list_filter = ('membership_type', 'status', 'expiry_date')
    search_fields = ('membership_number', 'student__username')
