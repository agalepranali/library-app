"""
Management command to seed dummy data for testing.
Usage:  python manage.py seed_data
        python manage.py seed_data --clear   (wipe existing seed data first)
"""

import random
from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = "Seed the database with dummy data for testing"

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing seeded data before creating new records",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            self.clear_data()

        self.stdout.write(self.style.MIGRATE_HEADING("\n=== Seeding Dummy Data ===\n"))
        self.create_courses()
        self.create_users()
        self.create_library_books()
        self.create_admissions()
        self.create_attendance()
        self.create_results()
        self.create_payments()
        self.create_quizzes()
        self.stdout.write(self.style.SUCCESS("\n✅  All dummy data created successfully!\n"))
        self.stdout.write(self.style.WARNING("Test accounts:"))
        self.stdout.write("  Student : student1 / Test@1234")
        self.stdout.write("  Teacher : teacher1 / Test@1234")
        self.stdout.write("  Admin   : admin    / admin@123")

    # ─────────────────────────────────────────────────────────────────────────
    def clear_data(self):
        from apps.payment.models import Payment
        from apps.academics.models import Attendance, TestResult
        from apps.admission.models import Admission
        from apps.library.models import LibraryBook, BookIssue
        from apps.accounts.models import User

        self.stdout.write("Clearing old seed data …")
        Payment.objects.filter(description__startswith="[seed]").delete()
        Attendance.objects.all().delete()
        TestResult.objects.all().delete()
        BookIssue.objects.all().delete()
        Admission.objects.all().delete()
        LibraryBook.objects.filter(vendor="SEED").delete()
        User.objects.filter(username__startswith="student").delete()
        User.objects.filter(username__startswith="teacher").delete()
        from apps.quiz.models import Quiz
        Quiz.objects.all().delete()
        self.stdout.write(self.style.WARNING("  Old seed data cleared."))

    # ─────────────────────────────────────────────────────────────────────────
    def create_courses(self):
        from apps.academics.models import Course, Subject

        self.stdout.write("Creating courses …")
        courses_data = [
            dict(code="C6E",  name="Class 6 – English Medium",  level="6th",  medium="english",  annual_fee=12000, monthly_fee=1100),
            dict(code="C9H",  name="Class 9 – Hindi Medium",    level="9th",  medium="hindi",    annual_fee=15000, monthly_fee=1400),
            dict(code="C10E", name="Class 10 – English Medium", level="10th", medium="english",  annual_fee=18000, monthly_fee=1700),
            dict(code="C12S", name="Class 12 – Science",        level="12th", medium="english",  annual_fee=22000, monthly_fee=2000),
        ]
        self.courses = []
        for d in courses_data:
            # unique_together is (level, medium) – use that as the lookup key
            course, _ = Course.objects.update_or_create(
                level=d["level"], medium=d["medium"],
                defaults={
                    "code": d["code"], "name": d["name"],
                    "annual_fee": d["annual_fee"], "monthly_fee": d["monthly_fee"],
                    "total_seats": 40, "available_seats": 30, "duration_months": 12,
                }
            )
            self.courses.append(course)

        # Subjects – unique_together is (course, code)
        self.subjects = []
        subject_names = ["Mathematics", "Science", "English", "Social Studies", "Hindi"]
        for course in self.courses:
            for sname in subject_names:
                code = f"{course.code}-{sname[:3].upper()}"
                subj, _ = Subject.objects.update_or_create(
                    course=course, code=code,
                    defaults={
                        "name": sname,
                        "total_marks": 100, "passing_marks": 40,
                    }
                )
                self.subjects.append(subj)

        self.stdout.write(f"  {len(self.courses)} courses, {len(self.subjects)} subjects created.")


    # ─────────────────────────────────────────────────────────────────────────
    def create_users(self):
        from apps.accounts.models import User

        self.stdout.write("Creating users …")

        # Admin (keep existing)
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@abhyas.com", "admin@123", role="admin")

        # Teachers
        self.teachers = []
        for i in range(1, 4):
            u, created = User.objects.get_or_create(username=f"teacher{i}", defaults={
                "email": f"teacher{i}@abhyas.com",
                "first_name": f"Teacher", "last_name": f"No{i}",
                "role": "teacher", "is_staff": False,
            })
            if created:
                u.set_password("Test@1234")
                u.save()
            self.teachers.append(u)

        # Students
        self.students = []
        first_names = ["Aarav", "Priya", "Rohit", "Sneha", "Vikram",
                       "Kavya", "Arjun", "Meera", "Karan", "Divya"]
        last_names  = ["Sharma", "Patel", "Singh", "Verma", "Gupta",
                       "Joshi", "Rao", "Nair", "Mehta", "Kumar"]
        for i in range(1, 11):
            u, created = User.objects.get_or_create(username=f"student{i}", defaults={
                "email": f"student{i}@abhyas.com",
                "first_name": first_names[i - 1],
                "last_name":  last_names[i - 1],
                "role": "student",
            })
            if created:
                u.set_password("Test@1234")
                u.save()
            self.students.append(u)

        self.stdout.write(f"  {len(self.teachers)} teachers, {len(self.students)} students created.")

    # ─────────────────────────────────────────────────────────────────────────
    def create_library_books(self):
        from apps.library.models import LibraryBook

        self.stdout.write("Creating library books …")
        books_data = [
            ("B001", "Mathematics Textbook Grade 10", "NCERT",     "NCERT Publications"),
            ("B002", "Science Made Simple",           "R.D. Sharma","Dhanpat Rai"),
            ("B003", "English Grammar & Composition", "Wren & Martin","S. Chand"),
            ("B004", "History of Modern India",       "Bipin Chandra","Orient Blackswan"),
            ("B005", "Physics for Class 12",          "H.C. Verma", "Bharati Bhawan"),
            ("B006", "Chemistry NCERT Part 1",        "NCERT",     "NCERT Publications"),
            ("B007", "Biology Concepts",              "Trueman",   "MBD Group"),
            ("B008", "Geography of India",            "Majid Husain","McGraw Hill"),
            ("B009", "Computer Science with Python",  "Sumita Arora","Dhanpat Rai"),
            ("B010", "Economics Class 12",            "T.R. Jain", "V.K. Global"),
        ]
        self.books = []
        for code, title, author, publisher in books_data:
            book, _ = LibraryBook.objects.get_or_create(book_code=code, defaults={
                "title": title, "author": author, "publisher": publisher,
                "accession_number": f"ACC-{code}",
                "acquisition_date": date(2024, 1, 1),
                "cost": Decimal("350.00"),
                "total_copies": 5, "available_copies": 4,
                "vendor": "SEED",
            })
            self.books.append(book)

        self.stdout.write(f"  {len(self.books)} books created.")

    # ─────────────────────────────────────────────────────────────────────────
    def create_admissions(self):
        from apps.admission.models import Admission

        self.stdout.write("Creating admissions …")
        count = 0
        for i, student in enumerate(self.students):
            if Admission.objects.filter(student=student).exists():
                continue
            course = self.courses[i % len(self.courses)]
            Admission.objects.create(
                student=student,
                course=course,
                admission_number=f"ADM2026{i+1:03d}",
                admission_student_id=f"ABY2026{i+1:03d}",
                date_of_birth=date(2008, random.randint(1,12), random.randint(1,28)),
                gender=random.choice(["M","F"]),
                contact_number=f"98{random.randint(10000000, 99999999)}",
                email_address=student.email,
                permanent_address=f"{random.randint(1,100)}, Main Street, City",
                city="Pune", state="Maharashtra", pincode="411001",
                previous_school="Government High School",
                total_fee=course.annual_fee,
                registration_fee=Decimal("500.00"),
                status=random.choice(["active","active","approved"]),
            )
            count += 1

        self.stdout.write(f"  {count} admissions created.")

    # ─────────────────────────────────────────────────────────────────────────
    def create_attendance(self):
        from apps.academics.models import Attendance, Subject

        self.stdout.write("Creating attendance records …")
        today = date.today()
        count = 0
        statuses = ["present","present","present","absent","late"]

        for student in self.students:
            # Get subjects for this student's course (via admission)
            try:
                admission = student.admission
                subjects = list(Subject.objects.filter(course=admission.course)[:3])
            except Exception:
                subjects = list(Subject.objects.all()[:3])

            for subj in subjects:
                for day_offset in range(30):
                    att_date = today - timedelta(days=day_offset)
                    if att_date.weekday() >= 6:   # skip Sunday
                        continue
                    Attendance.objects.get_or_create(
                        student=student, subject=subj, date=att_date,
                        defaults={
                            "status": random.choice(statuses),
                            "marked_by": random.choice(self.teachers),
                        }
                    )
                    count += 1

        self.stdout.write(f"  {count} attendance records created.")

    # ─────────────────────────────────────────────────────────────────────────
    def create_results(self):
        from apps.academics.models import TestResult, Subject

        self.stdout.write("Creating test results …")
        count = 0
        test_types = ["unit","unit","midterm","final"]

        for student in self.students:
            try:
                subjects = list(Subject.objects.filter(course=student.admission.course))
            except Exception:
                subjects = list(Subject.objects.all()[:3])

            for subj in subjects:
                for t_type in test_types[:2]:   # 2 tests per subject
                    obtained = Decimal(str(random.randint(40, 98)))
                    total    = Decimal("100")
                    test_date = date.today() - timedelta(days=random.randint(7, 60))
                    TestResult.objects.get_or_create(
                        student=student, subject=subj,
                        test_type=t_type, test_date=test_date,
                        defaults={
                            "obtained_marks": obtained,
                            "total_marks": total,
                        }
                    )
                    count += 1

        self.stdout.write(f"  {count} test results created.")

    # ─────────────────────────────────────────────────────────────────────────
    def create_payments(self):
        from apps.payment.models import Payment
        import uuid

        self.stdout.write("Creating payments …")
        count = 0
        for student in self.students:
            try:
                fee = student.admission.total_fee
            except Exception:
                fee = Decimal("15000")

            for month in range(1, 4):   # 3 months of payments
                p_date = date.today() - timedelta(days=30 * month)
                Payment.objects.get_or_create(
                    reference_id=f"REF-{student.username}-M{month}",
                    defaults={
                        "student": student,
                        "payment_type": "monthly_installment",
                        "amount": fee / 12,
                        "status": random.choice(["completed","completed","pending"]),
                        "description": f"[seed] Monthly installment #{month}",
                        "completed_at": timezone.make_aware(
                            timezone.datetime.combine(p_date, timezone.datetime.min.time())
                        ) if random.random() > 0.3 else None,
                        "due_date": p_date,
                    }
                )
                count += 1

        self.stdout.write(f"  {count} payment records created.")

    # ─────────────────────────────────────────────────────────────────────────
    def create_quizzes(self):
        from apps.quiz.models import Quiz, Question
        from apps.academics.models import Subject

        self.stdout.write("Creating quizzes …")
        count = 0
        q_count = 0
        
        subjects = list(Subject.objects.all()[:3])
        for subj in subjects:
            quiz, created = Quiz.objects.get_or_create(
                title=f"General {subj.name} Quiz",
                subject=subj,
                defaults={
                    "total_questions": 5,
                    "total_marks": 50,
                    "passing_marks": 20,
                    "duration_minutes": 30,
                    "quiz_type": "practice",
                    "difficulty_level": "medium",
                    "is_published": True,
                    "start_date": timezone.now(),
                    "end_date": timezone.now() + timedelta(days=365),
                    "created_by": random.choice(self.teachers)
                }
            )
            if created:
                quiz.courses.set([subj.course])
                count += 1
                
                # Create some questions
                for i in range(1, 6):
                    Question.objects.create(
                        quiz=quiz,
                        text=f"Sample Question {i} for {subj.name}?",
                        question_type="mcq",
                        marks=10,
                        option1="Option A",
                        option2="Option B",
                        option3="Option C",
                        option4="Option D",
                        correct_option=random.randint(1, 4),
                        explanation=f"Explanation for question {i}"
                    )
                    q_count += 1

        self.stdout.write(f"  {count} quizzes and {q_count} questions created.")
