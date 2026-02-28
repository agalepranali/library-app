"""
Admin configuration for Academics module - Extended
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import Course, Subject, Faculty, Timetable, Attendance, TestResult, Notes, Syllabus, FeeStructure


class SubjectInline(admin.TabularInline):
    model = Subject
    extra = 1


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'level', 'medium', 'total_seats', 'available_seats', 'annual_fee', 'is_active')
    list_filter = ('level', 'medium', 'is_active')
    search_fields = ('code', 'name')
    inlines = [SubjectInline]
    
    fieldsets = (
        ('Course Information', {
            'fields': ('code', 'name', 'level', 'medium', 'description')
        }),
        ('Capacity', {
            'fields': ('total_seats', 'available_seats')
        }),
        ('Fee', {
            'fields': ('annual_fee', 'monthly_fee')
        }),
        ('Duration', {
            'fields': ('duration_months',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )
    readonly_fields = ('available_seats',)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'course', 'subject_type', 'total_marks', 'is_optional')
    list_filter = ('course', 'subject_type', 'is_optional')
    search_fields = ('code', 'name')
    fieldsets = (
        ('Subject Information', {
            'fields': ('code', 'name', 'subject_type', 'course', 'description')
        }),
        ('Details', {
            'fields': ('books_code', 'total_marks', 'passing_marks', 'is_optional', 'is_active')
        }),
    )


@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ('get_full_name', 'subject', 'qualification', 'experience_years', 'is_active')
    list_filter = ('qualification', 'experience_years', 'is_active')
    search_fields = ('user__first_name', 'user__last_name', 'user__email')
    filter_horizontal = ('courses',)
    
    fieldsets = (
        ('User Account', {
            'fields': ('user',)
        }),
        ('Professional Details', {
            'fields': ('subject', 'courses', 'qualification', 'specialization', 'experience_years')
        }),
        ('Additional Information', {
            'fields': ('bio', 'office_hours', 'is_active'),
            'classes': ('collapse',)
        }),
    )
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Name'


@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):
    list_display = ('course', 'subject', 'faculty', 'day', 'start_time', 'end_time', 'room_number')
    list_filter = ('course', 'day', 'subject')
    search_fields = ('course__name', 'subject__name')
    readonly_fields = ('created_at',)


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'date', 'status_badge', 'marked_by')
    list_filter = ('date', 'status', 'subject')
    search_fields = ('student__username', 'subject__name')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Attendance Information', {
            'fields': ('student', 'subject', 'date', 'status')
        }),
        ('Additional', {
            'fields': ('notes', 'marked_by'),
            'classes': ('collapse',)
        }),
    )
    
    def status_badge(self, obj):
        colors = {
            'present': 'green',
            'absent': 'red',
            'leave': 'blue',
            'late': 'orange',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px;">{}</span>',
            colors.get(obj.status, 'gray'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'


@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'test_type', 'test_date', 'obtained_marks', 'percentage_badge', 'grade_badge')
    list_filter = ('test_type', 'test_date', 'subject')
    search_fields = ('student__username', 'subject__name')
    readonly_fields = ('percentage', 'grade', 'created_at', 'updated_at')
    date_hierarchy = 'test_date'
    
    fieldsets = (
        ('Test Information', {
            'fields': ('student', 'subject', 'test_type', 'test_date')
        }),
        ('Marks', {
            'fields': ('obtained_marks', 'total_marks', 'percentage', 'grade')
        }),
        ('Additional', {
            'fields': ('result_details', 'remarks'),
            'classes': ('collapse',)
        }),
    )
    
    def percentage_badge(self, obj):
        color = 'green' if obj.percentage >= 60 else 'red'
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px;">{:.1f}%</span>',
            color,
            obj.percentage
        )
    percentage_badge.short_description = 'Percentage'
    
    def grade_badge(self, obj):
        return format_html(
            '<strong style="font-size: 1.2em; color: #1f4788;">{}</strong>',
            obj.grade or '-'
        )
    grade_badge.short_description = 'Grade'


@admin.register(Notes)
class NotesAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'content_type', 'is_published', 'download_count', 'created_at')
    list_filter = ('content_type', 'is_published', 'subject', 'created_at')
    search_fields = ('title', 'description')
    filter_horizontal = ('courses',)
    readonly_fields = ('download_count', 'created_at', 'updated_at')


@admin.register(Syllabus)
class SyllabusAdmin(admin.ModelAdmin):
    list_display = ('course', 'version', 'effective_from', 'duration_weeks')
    list_filter = ('course', 'effective_from')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ('course', 'frequency', 'amount', 'is_active')
    list_filter = ('course', 'frequency', 'is_active')
