"""
Admin configuration for Academics module
"""

from django.contrib import admin
from .models import Course, Subject, Faculty, Timetable, Attendance, TestResult, Notes, Syllabus, FeeStructure


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'level', 'medium', 'total_seats', 'available_seats', 'annual_fee', 'is_active')
    list_filter = ('level', 'medium', 'is_active')
    search_fields = ('code', 'name')
    fieldsets = (
        ('Course Information', {'fields': ('code', 'name', 'level', 'medium', 'description')}),
        ('Capacity', {'fields': ('total_seats', 'available_seats')}),
        ('Fee', {'fields': ('annual_fee', 'monthly_fee')}),
        ('Duration', {'fields': ('duration_months',)}),
        ('Status', {'fields': ('is_active',)}),
    )
    readonly_fields = ('available_seats',)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'course', 'subject_type', 'total_marks', 'is_optional')
    list_filter = ('course', 'subject_type', 'is_optional')
    search_fields = ('code', 'name')


@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ('get_full_name', 'subject', 'qualification', 'experience_years', 'is_active')
    list_filter = ('qualification', 'experience_years', 'is_active')
    search_fields = ('user__first_name', 'user__last_name', 'user__email')
    filter_horizontal = ('courses',)
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Name'


@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):
    list_display = ('course', 'subject', 'faculty', 'day', 'start_time', 'end_time', 'room_number')
    list_filter = ('course', 'day', 'subject')
    search_fields = ('course__name', 'subject__name')
    # timetable model doesn't have created_at; remove from readonly fields
    readonly_fields = ()


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'date', 'status', 'marked_by')
    list_filter = ('date', 'status', 'subject')
    search_fields = ('student__username', 'subject__name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'test_type', 'test_date', 'obtained_marks', 'percentage', 'grade')
    list_filter = ('test_type', 'test_date', 'subject')
    search_fields = ('student__username', 'subject__name')
    readonly_fields = ('percentage', 'grade', 'created_at', 'updated_at')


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
