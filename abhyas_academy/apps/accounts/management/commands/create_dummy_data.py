"""
Management command to create dummy data for testing and demonstration
Usage: python manage.py create_dummy_data
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta, date
import random

from apps.academics.models import Course, Subject, Faculty, Attendance, TestResult
from apps.admission.models import Admission, AdmissionPayment
from apps.library.models import LibraryBook, BookIssue

User = get_user_model()


class Command(BaseCommand):
    help = 'Create dummy data to populate the database for testing and demonstration'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing dummy data before creating new data',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting dummy data creation...'))

        # Create courses
        self.stdout.write('Creating courses...')
        courses = self.create_courses()
        
        # Create subjects for each course
        self.stdout.write('Creating subjects...')
        self.create_subjects(courses)
        
        # Create teachers
        self.stdout.write('Creating teachers...')
        teachers = self.create_teachers(courses)
        
        # Create parents
        self.stdout.write('Creating parents...')
        parents = self.create_parents()
        
        # Create students and admissions
        self.stdout.write('Creating students and admissions...')
        students = self.create_students(courses, parents)
        
        # Create academic records
        self.stdout.write('Creating attendance records...')
        self.create_attendance(students)
        
        self.stdout.write('Creating test results...')
        self.create_test_results(students)
        
        # Create library books
        self.stdout.write('Creating library books...')
        self.create_library_books()

        self.stdout.write(self.style.SUCCESS(
            '\n✓ Dummy data created successfully!\n'
            '  Admin login: username=admin, password=admin@123\n'
            '  Student login examples: student_1@academy.com\n'
            '  Teacher login examples: teacher_1@academy.com\n'
        ))

    def create_courses(self):
        """Create sample courses"""
        courses_data = [
            {
                'code': 'CLK-06-EM',
                'name': 'Class 6 - English Medium',
                'level': '6th',
                'medium': 'english',
                'annual_fee': 50000,
                'monthly_fee': 5000,
            },
            {
                'code': 'CLK-09-EM',
                'name': 'Class 9 - English Medium',
                'level': '9th',
                'medium': 'english',
                'annual_fee': 65000,
                'monthly_fee': 6500,
            },
            {
                'code': 'CLK-10-EM',
                'name': 'Class 10 - English Medium',
                'level': '10th',
                'medium': 'english',
                'annual_fee': 70000,
                'monthly_fee': 7000,
            },
            {
                'code': 'CLK-12-EM',
                'name': 'Class 12 - English Medium',
                'level': '12th',
                'medium': 'english',
                'annual_fee': 85000,
                'monthly_fee': 8500,
            },
        ]
        
        courses = []
        for data in courses_data:
            course, created = Course.objects.get_or_create(
                level=data['level'],
                medium=data['medium'],
                defaults={
                    'code': data['code'],
                    'name': data['name'],
                    'annual_fee': data['annual_fee'],
                    'monthly_fee': data['monthly_fee'],
                    'total_seats': 50,
                    'available_seats': 50,
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created course: {course.name}')
            courses.append(course)
        
        return courses

    def create_subjects(self, courses):
        """Create subjects for courses"""
        subjects_map = {
            '6th': ['English', 'Mathematics', 'Science', 'Social Studies', 'Hindi'],
            '9th': ['English', 'Mathematics', 'Science', 'Social Studies', 'Hindi'],
            '10th': ['English', 'Mathematics', 'Science', 'Social Studies', 'Sanskrit'],
            '12th': ['English', 'Mathematics', 'Physics', 'Chemistry', 'Biology', 'Economics'],
        }
        
        for course in courses:
            level = course.level
            if level in subjects_map:
                for subject_name in subjects_map[level]:
                    code = f"{course.code}-{subject_name[:3].upper()}"
                    subject, created = Subject.objects.get_or_create(
                        code=code,
                        defaults={
                            'name': subject_name,
                            'course': course,
                            'subject_type': 'core',
                            'total_marks': 100,
                            'passing_marks': 33,
                        }
                    )
                    if created:
                        self.stdout.write(f'  ✓ Created subject: {subject_name} for {course.name}')

    def create_teachers(self, courses):
        """Create teacher accounts"""
        teachers_data = [
            {
                'username': 'teacher_1',
                'first_name': 'Rajesh',
                'last_name': 'Kumar',
                'email': 'teacher_1@academy.com',
                'phone': '9876543210',
                'gender': 'M',
                'date_of_birth': date(1985, 5, 15),
                'qualification': 'msc',
                'experience_years': 8,
                'subject_preference': 'Mathematics',
            },
            {
                'username': 'teacher_2',
                'first_name': 'Priya',
                'last_name': 'Sharma',
                'email': 'teacher_2@academy.com',
                'phone': '9876543211',
                'gender': 'F',
                'date_of_birth': date(1988, 3, 20),
                'qualification': 'med',
                'experience_years': 6,
                'subject_preference': 'English',
            },
            {
                'username': 'teacher_3',
                'first_name': 'Amit',
                'last_name': 'Singh',
                'email': 'teacher_3@academy.com',
                'phone': '9876543212',
                'gender': 'M',
                'date_of_birth': date(1990, 7, 10),
                'qualification': 'msc',
                'experience_years': 5,
                'subject_preference': 'Science',
            },
        ]
        
        teachers = []
        for data in teachers_data:
            user, user_created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                    'email': data['email'],
                    'phone': data['phone'],
                    'gender': data['gender'],
                    'date_of_birth': data['date_of_birth'],
                    'role': 'teacher',
                    'is_active': True,
                }
            )
            
            if user_created:
                user.set_password('teacher@123')
                user.save()
                self.stdout.write(f'  ✓ Created teacher: {user.get_full_name()} ({data["email"]})')
            
            # Create Faculty profile
            faculty, faculty_created = Faculty.objects.get_or_create(
                user=user,
                defaults={
                    'qualification': data['qualification'],
                    'experience_years': data['experience_years'],
                    'bio': f'Experienced {data["subject_preference"]} teacher with {data["experience_years"]} years of experience.',
                    'is_active': True,
                }
            )
            
            if faculty_created:
                # Assign courses to teacher
                faculty.courses.set(courses[:random.randint(1, min(3, len(courses)))])
            
            teachers.append(user)
        
        return teachers

    def create_parents(self):
        """Create parent accounts"""
        parents_data = [
            {
                'username': 'parent_1',
                'first_name': 'Vikram',
                'last_name': 'Patel',
                'email': 'parent_1@academy.com',
                'phone': '9876543220',
                'gender': 'M',
            },
            {
                'username': 'parent_2',
                'first_name': 'Anjali',
                'last_name': 'Verma',
                'email': 'parent_2@academy.com',
                'phone': '9876543221',
                'gender': 'F',
            },
            {
                'username': 'parent_3',
                'first_name': 'Suraj',
                'last_name': 'Gupta',
                'email': 'parent_3@academy.com',
                'phone': '9876543222',
                'gender': 'M',
            },
        ]
        
        parents = []
        for data in parents_data:
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                    'email': data['email'],
                    'phone': data['phone'],
                    'gender': data['gender'],
                    'role': 'parent',
                    'is_active': True,
                }
            )
            
            if created:
                user.set_password('parent@123')
                user.save()
                self.stdout.write(f'  ✓ Created parent: {user.get_full_name()} ({data["email"]})')
            
            parents.append(user)
        
        return parents

    def create_students(self, courses, parents):
        """Create student accounts and admissions"""
        students = []
        first_names = ['Aarav', 'Vivaan', 'Arjun', 'Rohan', 'Karan', 'Nikhil', 'Ananya', 'Diya', 'Shreya', 'Pooja', 'Ishita', 'Nisha', 'Aditya', 'Varun', 'Sanjay']
        last_names = ['Sharma', 'Kumar', 'Singh', 'Patel', 'Gupta', 'Verma', 'Joshi', 'Desai', 'Kapoor', 'Malhotra']
        
        for i in range(1, 16):
            first_name = random.choice(first_names)
            last_name = random.choice(last_names)
            username = f'student_{i}'
            email = f'student_{i}@academy.com'
            
            user, user_created = User.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                    'email': email,
                    'phone': f'989654321{i:02d}',
                    'gender': random.choice(['M', 'F']),
                    'date_of_birth': date(2010 - random.randint(1, 3), random.randint(1, 12), random.randint(1, 28)),
                    'role': 'student',
                    'is_active': True,
                }
            )
            
            if user_created:
                user.set_password('student@123')
                user.save()
                self.stdout.write(f'  ✓ Created student: {user.get_full_name()} ({email})')
            
            # Create Admission record
            course = random.choice(courses)
            admission_number = f"ADM{timezone.now().year}{i:04d}"
            admission_student_id = f"STU{timezone.now().year}{i:04d}"
            
            admission, admission_created = Admission.objects.get_or_create(
                student=user,
                defaults={
                    'course': course,
                    'parent': random.choice(parents + [None]),
                    'admission_type': 'regular',
                    'admission_number': admission_number,
                    'admission_student_id': admission_student_id,
                    'date_of_birth': user.date_of_birth,
                    'gender': user.gender or 'M',
                    'contact_number': user.phone or '9876543210',
                    'email_address': user.email,
                    'permanent_address': f'{i} Street, Kolkata, India',
                    'current_address': f'{i} Street, Kolkata, India',
                    'city': 'Kolkata',
                    'state': 'West Bengal',
                    'country': 'India',
                    'pincode': '700001',
                    'previous_school': f'School {i}',
                    'previous_grade_percentage': 80 + random.randint(0, 15),
                    'total_fee': float(course.annual_fee),
                    'status': 'active',
                    'approved_by': User.objects.filter(role='admin').first(),
                }
            )
            
            if admission_created:
                admission.approval_date = timezone.now()
                admission.save()
                self.stdout.write(f'  ✓ Created admission for {user.get_full_name()} to {course.name}')
                
                # Create admission payment record
                AdmissionPayment.objects.get_or_create(
                    admission=admission,
                    defaults={
                        'amount': course.annual_fee,
                        'payment_method': 'online',
                        'payment_status': 'completed' if random.random() > 0.3 else 'pending',
                        'description': 'Annual Fee Payment',
                        'due_date': timezone.now().date() + timedelta(days=365),
                        'payment_date': timezone.now().date() if random.random() > 0.3 else None,
                    }
                )
            
            students.append((user, admission))
        
        return students

    def create_attendance(self, students):
        """Create attendance records for students"""
        for user, admission in students:
            course = admission.course
            subjects = course.subjects.all()
            
            if not subjects.exists():
                continue
            
            subject = subjects.first()
            
            # Create attendance for last 20 days
            for days_ago in range(1, 21):
                date_obj = timezone.now().date() - timedelta(days=days_ago)
                
                # Skip weekends
                if date_obj.weekday() >= 5:
                    continue
                
                status_choice = random.choice(['present', 'absent', 'leave', 'late'])
                
                Attendance.objects.get_or_create(
                    student=user,
                    subject=subject,
                    date=date_obj,
                    defaults={
                        'status': status_choice,
                    }
                )
        
        self.stdout.write('  ✓ Created attendance records')

    def create_test_results(self, students):
        """Create test result records"""
        for user, admission in students:
            course = admission.course
            subjects = course.subjects.all()
            
            if not subjects.exists():
                continue
            
            for subject in subjects:
                obtained_marks = random.randint(20, 95)
                total_marks = 100
                
                TestResult.objects.get_or_create(
                    student=user,
                    subject=subject,
                    test_type='unit',
                    test_date=timezone.now().date() - timedelta(days=random.randint(1, 30)),
                    defaults={
                        'obtained_marks': obtained_marks,
                        'total_marks': total_marks,
                        'percentage': (obtained_marks / total_marks) * 100,
                        'grade': self.get_grade(obtained_marks, total_marks),
                        'remarks': 'Good performance' if obtained_marks >= 75 else 'Average' if obtained_marks >= 50 else 'Needs improvement',
                    }
                )
        
        self.stdout.write('  ✓ Created test result records')

    def create_library_books(self):
        """Create sample library books"""
        books_data = [
            {'title': 'Mathematics for Class 10', 'author': 'R.D. Sharma', 'isbn': '978-8-125-941395-1', 'quantity': 5},
            {'title': 'Science Textbook Class 10', 'author': 'NCERT', 'isbn': '978-81-7525-863-2', 'quantity': 8},
            {'title': 'English Grammar and Composition', 'author': 'Wren & Martin', 'isbn': '978-81-318-0001-5', 'quantity': 6},
            {'title': 'Social Studies Class 10', 'author': 'NCERT', 'isbn': '978-81-7525-864-9', 'quantity': 5},
            {'title': 'Physics Concepts', 'author': 'H.C. Verma', 'isbn': '978-81-7525-273-9', 'quantity': 4},
            {'title': 'Chemistry Guide', 'author': 'O.P. Tandon', 'isbn': '978-81-7224-080-6', 'quantity': 4},
            {'title': 'Biology Essentials', 'author': 'Trueman', 'isbn': '978-81-7525-825-0', 'quantity': 3},
            {'title': 'Computer Science Fundamentals', 'author': 'Various', 'isbn': '978-81-9027-905-8', 'quantity': 5},
        ]
        
        book_count = 0
        for data in books_data:
            for i in range(data['quantity']):
                book_count += 1
                book_code = f"BK{book_count:04d}"
                accession_number = f"ACC{book_count:06d}"
                
                try:
                    book, created = LibraryBook.objects.get_or_create(
                        accession_number=accession_number,
                        defaults={
                            'book_code': book_code,
                            'title': data['title'],
                            'author': data['author'],
                            'isbn': f"{data['isbn']}-{i}",
                            'publisher': 'Academic Publishers',
                            'publication_year': 2020,
                            'total_copies': 1,
                            'available_copies': 1,
                            'acquisition_date': date(2020, 1, 1),
                            'cost': 500.00,
                            'is_active': True,
                        }
                    )
                except Exception:
                    # Skip if there are any duplicate issues
                    continue
        
        self.stdout.write('  ✓ Created library books')

    def get_grade(self, marks, total_marks):
        """Calculate grade based on marks"""
        percentage = (marks / total_marks) * 100
        if percentage >= 90:
            return 'A+'
        elif percentage >= 80:
            return 'A'
        elif percentage >= 70:
            return 'B'
        elif percentage >= 60:
            return 'C'
        elif percentage >= 50:
            return 'D'
        else:
            return 'F'
