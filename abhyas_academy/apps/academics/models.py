"""
Models for Academics, Courses, Faculty, and Results
"""

from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid

User = get_user_model()


class Course(models.Model):
    """
    Academic courses offered by the academy
    Covers classes 6th to 12th and entrance coaching
    """
    
    MEDIUM_CHOICES = [
        ('english', 'English Medium'),
        ('hindi', 'Hindi Medium'),
        ('bilingual', 'Bilingual'),
    ]
    
    COURSE_LEVEL = [
        ('6th', '6th Class'),
        ('7th', '7th Class'),
        ('8th', '8th Class'),
        ('9th', '9th Class'),
        ('10th', '10th Class'),
        ('11th', '11th Class'),
        ('12th', '12th Class'),
        ('entrance', 'Entrance Coaching'),
        ('competitive', 'Competitive Exam Preparation'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    level = models.CharField(max_length=50, choices=COURSE_LEVEL)
    medium = models.CharField(max_length=20, choices=MEDIUM_CHOICES)
    description = models.TextField(blank=True, null=True)
    duration_months = models.IntegerField(default=12)
    total_seats = models.IntegerField(default=50)
    available_seats = models.IntegerField(default=50)
    annual_fee = models.DecimalField(max_digits=10, decimal_places=2)
    monthly_fee = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'courses'
        ordering = ['level']
        unique_together = ['level', 'medium']
    
    def __str__(self):
        return f"{self.name} ({self.medium})"
    
    def get_available_seats(self):
        from apps.admission.models import Admission
        admitted = Admission.objects.filter(
            course=self,
            status__in=['approved', 'active']
        ).count()
        return self.total_seats - admitted


class Subject(models.Model):
    """
    Subjects taught in the academy
    """
    
    SUBJECT_TYPE_CHOICES = [
        ('core', 'Core Subject'),
        ('elective', 'Elective Subject'),
        ('skill', 'Skill Development'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    subject_type = models.CharField(max_length=20, choices=SUBJECT_TYPE_CHOICES, default='core')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='subjects')
    description = models.TextField(blank=True, null=True)
    books_code = models.CharField(max_length=200, blank=True, null=True, help_text="Comma-separated book codes")
    total_marks = models.IntegerField(default=100)
    passing_marks = models.IntegerField(default=40)
    is_optional = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'subjects'
        ordering = ['course', 'name']
        unique_together = ['course', 'code']
    
    def __str__(self):
        return f"{self.name} ({self.course.name})"


class Faculty(models.Model):
    """
    Faculty profiles and information
    """
    
    QUALIFICATION_CHOICES = [
        ('bsc', 'Bachelor of Science'),
        ('bcom', 'Bachelor of Commerce'),
        ('ba', 'Bachelor of Arts'),
        ('msc', 'Master of Science'),
        ('mcom', 'Master of Commerce'),
        ('ma', 'Master of Arts'),
        ('bed', 'Bachelor of Education'),
        ('med', 'Master of Education'),
        ('phd', 'PhD'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='faculty_profile')
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True)
    courses = models.ManyToManyField(Course, related_name='faculty_members')
    qualification = models.CharField(max_length=50, choices=QUALIFICATION_CHOICES)
    specialization = models.CharField(max_length=200, blank=True, null=True)
    experience_years = models.IntegerField(validators=[MinValueValidator(0)])
    bio = models.TextField(blank=True, null=True)
    office_hours = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'faculty'
        ordering = ['user__first_name']
        verbose_name_plural = 'Faculty Members'
    
    def __str__(self):
        return f"Dr. {self.user.get_full_name()}" if self.qualification == 'phd' else self.user.get_full_name()


class Timetable(models.Model):
    """
    Class timetable scheduling
    """
    
    DAY_CHOICES = [
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='timetables')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, blank=True)
    day = models.CharField(max_length=20, choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    room_number = models.CharField(max_length=20, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'timetables'
        ordering = ['course', 'day', 'start_time']
        unique_together = ['course', 'day', 'start_time', 'end_time']
    
    def __str__(self):
        return f"{self.course.name} - {self.subject.name} ({self.day})"


class Attendance(models.Model):
    """
    Student attendance tracking (per class/day)
    """
    
    ATTENDANCE_STATUS = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('leave', 'Leave'),
        ('late', 'Late'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attendance', limit_choices_to={'role': 'student'})
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=20, choices=ATTENDANCE_STATUS)
    notes = models.TextField(blank=True, null=True)
    marked_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='marked_attendance')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'attendance'
        ordering = ['-date']
        unique_together = ['student', 'subject', 'date']
    
    def __str__(self):
        return f"{self.student.username} - {self.date} ({self.status})"


class TestResult(models.Model):
    """
    Student test and exam results
    """
    
    TEST_TYPE = [
        ('unit', 'Unit Test'),
        ('midterm', 'Midterm Exam'),
        ('final', 'Final Exam'),
        ('assignment', 'Assignment'),
        ('quiz', 'Quiz'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='test_results', limit_choices_to={'role': 'student'})
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    test_type = models.CharField(max_length=20, choices=TEST_TYPE)
    test_date = models.DateField()
    obtained_marks = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0)])
    total_marks = models.DecimalField(max_digits=5, decimal_places=2)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    grade = models.CharField(max_length=5, blank=True, null=True)
    result_details = models.JSONField(default=dict, blank=True)  # Store question-wise details
    remarks = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'test_results'
        ordering = ['-test_date']
        unique_together = ['student', 'subject', 'test_type', 'test_date']
    
    def __str__(self):
        return f"{self.student.username} - {self.subject.name} ({self.test_type})"
    
    def save(self, *args, **kwargs):
        """Calculate percentage and grade on save"""
        if self.total_marks > 0:
            self.percentage = (self.obtained_marks / self.total_marks) * 100
            
            # Assign grade based on percentage
            if self.percentage >= 90:
                self.grade = 'A+'
            elif self.percentage >= 80:
                self.grade = 'A'
            elif self.percentage >= 70:
                self.grade = 'B'
            elif self.percentage >= 60:
                self.grade = 'C'
            elif self.percentage >= 50:
                self.grade = 'D'
            else:
                self.grade = 'F'
        super().save(*args, **kwargs)


class Note(models.Model):
    """
    Study materials and notes
    """
    
    CONTENT_TYPE = [
        ('pdf', 'PDF Document'),
        ('video', 'Video Link'),
        ('document', 'Word Document'),
        ('image', 'Image/Diagram'),
        ('link', 'External Link'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='study_notes')
    title = models.CharField(max_length=300)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE)
    description = models.TextField(blank=True, null=True)
    file = models.FileField(upload_to='notes/', blank=True, null=True)
    external_link = models.URLField(blank=True, null=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='uploaded_notes')
    courses = models.ManyToManyField(Course)
    is_published = models.BooleanField(default=False)
    download_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'notes'
        verbose_name = 'Note'
        verbose_name_plural = 'Notes'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class Syllabus(models.Model):
    """
    Course syllabus and curriculum details
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.OneToOneField(Course, on_delete=models.CASCADE, related_name='syllabus')
    pdf_file = models.FileField(upload_to='syllabus/')
    content = models.TextField(blank=True, null=True)
    chapters = models.JSONField(default=list, blank=True)  # List of chapters/topics
    duration_weeks = models.IntegerField(default=36)
    version = models.CharField(max_length=20, default='1.0')
    effective_from = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'syllabi'
        verbose_name = 'Syllabus'
        verbose_name_plural = 'Syllabi'
    
    def __str__(self):
        return f"Syllabus - {self.course.name}"


class FeeStructure(models.Model):
    """
    Flexible fee structure with installment options
    """
    
    PAYMENT_FREQUENCY = [
        ('annual', 'Annual'),
        ('semester', 'Semester'),
        ('quarterly', 'Quarterly'),
        ('monthly', 'Monthly'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='fee_structures')
    frequency = models.CharField(max_length=20, choices=PAYMENT_FREQUENCY)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'fee_structures'
        ordering = ['course', 'frequency']
    
    def __str__(self):
        return f"{self.course.name} - {self.frequency} (₹{self.amount})"
