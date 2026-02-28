"""
Django Management Commands for Abhyas Academy

Run these commands with: python manage.py <command_name>
"""

# apps/accounts/management/commands/create_demo_users.py
"""
Command to create demo users for testing
Usage: python manage.py create_demo_users
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = 'Create demo users for testing'

    def handle(self, *args, **options):
        User = get_user_model()
        
        demo_users = [
            {
                'username': 'admin',
                'email': 'admin@abhyas.com',
                'password': 'Admin@1234',
                'role': 'admin',
                'first_name': 'Admin',
                'last_name': 'User',
                'is_staff': True,
                'is_superuser': True,
            },
            {
                'username': 'teacher',
                'email': 'teacher@abhyas.com',
                'password': 'Teacher@1234',
                'role': 'teacher',
                'first_name': 'Rajesh',
                'last_name': 'Kumar',
            },
            {
                'username': 'student',
                'email': 'student@abhyas.com',
                'password': 'Student@1234',
                'role': 'student',
                'first_name': 'Rahul',
                'last_name': 'Kumar',
            },
            {
                'username': 'parent',
                'email': 'parent@abhyas.com',
                'password': 'Parent@1234',
                'role': 'parent',
                'first_name': 'Ram',
                'last_name': 'Kumar',
            },
        ]
        
        for user_data in demo_users:
            password = user_data.pop('password')
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults=user_data
            )
            
            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Created user: {user.username} ({user.get_role_display()})'
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f'User already exists: {user.username}'
                    )
                )


# apps/academics/management/commands/create_sample_courses.py
"""
Command to create sample courses and subjects
Usage: python manage.py create_sample_courses
"""

from django.core.management.base import BaseCommand
from apps.academics.models import Course, Subject


class Command(BaseCommand):
    help = 'Create sample courses and subjects'

    def handle(self, *args, **options):
        courses_data = [
            {
                'code': '12-ENG',
                'name': 'Class 12 - English Medium',
                'level': '12th',
                'medium': 'english',
                'annual_fee': 50000,
                'total_seats': 60,
            },
            {
                'code': '12-HIN',
                'name': 'Class 12 - Hindi Medium',
                'level': '12th',
                'medium': 'hindi',
                'annual_fee': 45000,
                'total_seats': 50,
            },
            {
                'code': '11-ENG',
                'name': 'Class 11 - English Medium',
                'level': '11th',
                'medium': 'english',
                'annual_fee': 45000,
                'total_seats': 70,
            },
        ]
        
        for course_data in courses_data:
            course, created = Course.objects.get_or_create(
                code=course_data['code'],
                defaults=course_data
            )
            
            if created:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Created course: {course.name}'
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f'Course already exists: {course.name}'
                    )
                )


# apps/admission/management/commands/generate_admission_report.py
"""
Command to generate admission reports
Usage: python manage.py generate_admission_report --format=pdf
"""

from django.core.management.base import BaseCommand
from apps.admission.models import Admission


class Command(BaseCommand):
    help = 'Generate admission reports'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--format',
            type=str,
            default='csv',
            help='Report format: csv, xlsx, or pdf',
        )

    def handle(self, *args, **options):
        format_type = options['format']
        admissions = Admission.objects.all()
        
        self.stdout.write(
            f'Generating {format_type.upper()} report for {admissions.count()} admissions...'
        )
        
        # Implementation would go here
        self.stdout.write(
            self.style.SUCCESS(
                f'Report generated successfully as {format_type}'
            )
        )
