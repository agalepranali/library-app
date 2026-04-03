"""
Seed command — creates realistic Indian dummy data for testing.

Usage:
    python manage.py seed_indian_data           # create all seed data
    python manage.py seed_indian_data --flush   # delete existing seed data first, then recreate
"""

import uuid
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

User = get_user_model()


class Command(BaseCommand):
    help = "Seed the database with Indian dummy data for testing"

    def add_arguments(self, parser):
        parser.add_argument(
            "--flush",
            action="store_true",
            help="Delete all existing seed users/data before creating new ones",
        )

    def handle(self, *args, **options):
        if options["flush"]:
            self._flush()

        self.stdout.write(self.style.MIGRATE_HEADING("Seeding database..."))

        courses = self._create_courses()
        self.stdout.write(self.style.SUCCESS(f"  OK {len(courses)} courses"))

        subjects = self._create_subjects(courses)
        self.stdout.write(self.style.SUCCESS(f"  OK {len(subjects)} subjects"))

        admin = self._create_admin()
        self.stdout.write(self.style.SUCCESS("  OK Admin user"))

        teachers = self._create_teachers(courses)
        self.stdout.write(self.style.SUCCESS(f"  OK {len(teachers)} teachers"))

        parents = self._create_parents()
        self.stdout.write(self.style.SUCCESS(f"  OK {len(parents)} parents"))

        students = self._create_students()
        self.stdout.write(self.style.SUCCESS(f"  OK {len(students)} students"))

        admissions = self._create_admissions(students, parents, courses)
        self.stdout.write(self.style.SUCCESS(f"  OK {len(admissions)} admissions"))

        self._create_attendance(students, subjects)
        self.stdout.write(self.style.SUCCESS("  OK Attendance records"))

        self._create_results(students, subjects)
        self.stdout.write(self.style.SUCCESS("  OK Test results"))

        books = self._create_books(subjects)
        self.stdout.write(self.style.SUCCESS(f"  OK {len(books)} library books"))

        self._create_memberships(students)
        self.stdout.write(self.style.SUCCESS("  OK Library memberships"))

        self._create_payments(students, admissions)
        self.stdout.write(self.style.SUCCESS("  OK Payments"))

        self._create_accountant_librarian()
        self.stdout.write(self.style.SUCCESS("  OK Accountant & Librarian users"))

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("=" * 55))
        self.stdout.write(self.style.SUCCESS("Seed complete! Login credentials:"))
        self.stdout.write(self.style.SUCCESS("=" * 55))
        self.stdout.write("  Admin       -> admin / admin@123")
        self.stdout.write("  Teachers    -> arjun.sharma / teacher@123")
        self.stdout.write("               priya.verma / teacher@123")
        self.stdout.write("  Students    -> rahul.gupta / student@123")
        self.stdout.write("               anjali.singh / student@123")
        self.stdout.write("               vikram.patel / student@123")
        self.stdout.write("               sneha.mishra / student@123")
        self.stdout.write("               rohan.joshi / student@123")
        self.stdout.write("  Parents     -> suresh.gupta / parent@123")
        self.stdout.write("  Accountant  -> accountant / accountant@123")
        self.stdout.write("  Librarian   -> librarian / librarian@123")
        self.stdout.write("=" * 55)

    # ------------------------------------------------------------------
    # FLUSH
    # ------------------------------------------------------------------

    def _flush(self):
        usernames = [
            "admin", "arjun.sharma", "priya.verma",
            "rahul.gupta", "anjali.singh", "vikram.patel",
            "sneha.mishra", "rohan.joshi",
            "suresh.gupta", "kavita.singh", "ramesh.patel",
            "geeta.mishra", "ashok.joshi",
            "accountant", "librarian",
        ]
        deleted, _ = User.objects.filter(username__in=usernames).delete()
        self.stdout.write(self.style.WARNING(f"  Flushed {deleted} users and related records"))

    # ------------------------------------------------------------------
    # COURSES
    # ------------------------------------------------------------------

    def _create_courses(self):
        from apps.academics.models import Course

        # Fetch existing courses by level+medium (they have a unique_together constraint)
        # and only create ones that don't exist yet.
        new_courses = [
            dict(code="NEET-PREP", name="NEET Preparation", level="competitive",
                 medium="english", duration_months=24, total_seats=25,
                 available_seats=20, annual_fee=Decimal("36000.00"),
                 monthly_fee=Decimal("3200.00"),
                 description="Intensive NEET prep covering Biology, Physics, and Chemistry."),
            dict(code="JEE-PREP", name="JEE Mains & Advanced", level="entrance",
                 medium="english", duration_months=24, total_seats=25,
                 available_seats=18, annual_fee=Decimal("40000.00"),
                 monthly_fee=Decimal("3600.00"),
                 description="JEE preparation with focus on Maths, Physics, and Chemistry."),
        ]
        for d in new_courses:
            Course.objects.get_or_create(level=d["level"], medium=d["medium"], defaults=d)

        # Return the four courses we'll use for seeding
        lookup = [
            ("10th", "english"),
            ("12th", "english"),
            ("competitive", "english"),
            ("entrance", "english"),
        ]
        courses = []
        for level, medium in lookup:
            try:
                courses.append(Course.objects.get(level=level, medium=medium))
            except Course.DoesNotExist:
                pass
        return courses

    # ------------------------------------------------------------------
    # SUBJECTS
    # ------------------------------------------------------------------

    def _create_subjects(self, courses):
        from apps.academics.models import Subject

        # Map by (level, medium) since we don't know codes of pre-existing courses
        level_map = {(c.level, c.medium): c for c in courses}
        c10  = level_map.get(("10th", "english"))
        c12  = level_map.get(("12th", "english"))
        neet = level_map.get(("competitive", "english"))
        jee  = level_map.get(("entrance", "english"))

        data = []
        if c10:
            data += [
                dict(code="C10-MATH", name="Mathematics",    subject_type="core", course=c10,  total_marks=100, passing_marks=33),
                dict(code="C10-SCI",  name="Science",        subject_type="core", course=c10,  total_marks=100, passing_marks=33),
                dict(code="C10-ENG",  name="English",        subject_type="core", course=c10,  total_marks=100, passing_marks=33),
                dict(code="C10-SST",  name="Social Science", subject_type="core", course=c10,  total_marks=100, passing_marks=33),
            ]
        if c12:
            data += [
                dict(code="C12-PHY",  name="Physics",    subject_type="core", course=c12,  total_marks=100, passing_marks=33),
                dict(code="C12-CHEM", name="Chemistry",  subject_type="core", course=c12,  total_marks=100, passing_marks=33),
                dict(code="C12-MATH", name="Mathematics",subject_type="core", course=c12,  total_marks=100, passing_marks=33),
            ]
        if neet:
            data += [
                dict(code="NEET-BIO",  name="Biology",   subject_type="core", course=neet, total_marks=180, passing_marks=72),
                dict(code="NEET-PHY",  name="Physics",   subject_type="core", course=neet, total_marks=180, passing_marks=72),
                dict(code="NEET-CHEM", name="Chemistry", subject_type="core", course=neet, total_marks=180, passing_marks=72),
            ]

        subjects = []
        for d in data:
            obj, _ = Subject.objects.get_or_create(code=d["code"], defaults=d)
            subjects.append(obj)
        return subjects

    # ------------------------------------------------------------------
    # ADMIN
    # ------------------------------------------------------------------

    def _create_admin(self):
        user, created = User.objects.get_or_create(
            username="admin",
            defaults=dict(
                email="admin@abhyasacademy.in",
                first_name="Rajesh",
                last_name="Sharma",
                role="admin",
                gender="M",
                phone="9000000001",
                city="Pune",
                state="Maharashtra",
                is_staff=True,
                is_superuser=True,
                is_email_verified=True,
            ),
        )
        if created:
            user.set_password("admin@123")
            user.save()
        return user

    # ------------------------------------------------------------------
    # TEACHERS
    # ------------------------------------------------------------------

    def _create_teachers(self, courses):
        from apps.academics.models import Faculty

        teacher_data = [
            dict(
                username="arjun.sharma",
                email="arjun.sharma@abhyasacademy.in",
                first_name="Arjun",
                last_name="Sharma",
                gender="M",
                phone="9000000002",
                date_of_birth=date(1985, 4, 12),
                city="Pune",
                state="Maharashtra",
                address="42, Shivaji Nagar, Pune",
            ),
            dict(
                username="priya.verma",
                email="priya.verma@abhyasacademy.in",
                first_name="Priya",
                last_name="Verma",
                gender="F",
                phone="9000000003",
                date_of_birth=date(1990, 8, 25),
                city="Pune",
                state="Maharashtra",
                address="15, Koregaon Park, Pune",
            ),
        ]

        teachers = []
        for d in teacher_data:
            user, created = User.objects.get_or_create(
                username=d["username"],
                defaults={**d, "role": "teacher", "is_email_verified": True},
            )
            if created:
                user.set_password("teacher@123")
                user.save()

            # Create Faculty profile
            Faculty.objects.get_or_create(
                user=user,
                defaults=dict(
                    qualification="msc",
                    specialization="Mathematics & Science",
                    experience_years=8,
                    is_active=True,
                ),
            )
            if hasattr(teachers, "append"):
                teachers.append(user)
            else:
                teachers = [user]
        return teachers

    # ------------------------------------------------------------------
    # PARENTS
    # ------------------------------------------------------------------

    def _create_parents(self):
        parent_data = [
            dict(username="suresh.gupta", email="suresh.gupta@gmail.com",
                 first_name="Suresh", last_name="Gupta", gender="M",
                 phone="9100000001", city="Pune", state="Maharashtra",
                 address="7, Sadashiv Peth, Pune"),
            dict(username="kavita.singh", email="kavita.singh@gmail.com",
                 first_name="Kavita", last_name="Singh", gender="F",
                 phone="9100000002", city="Pune", state="Maharashtra",
                 address="23, Aundh, Pune"),
            dict(username="ramesh.patel", email="ramesh.patel@gmail.com",
                 first_name="Ramesh", last_name="Patel", gender="M",
                 phone="9100000003", city="Nashik", state="Maharashtra",
                 address="88, Gangapur Road, Nashik"),
            dict(username="geeta.mishra", email="geeta.mishra@gmail.com",
                 first_name="Geeta", last_name="Mishra", gender="F",
                 phone="9100000004", city="Pune", state="Maharashtra",
                 address="5, Baner Road, Pune"),
            dict(username="ashok.joshi", email="ashok.joshi@gmail.com",
                 first_name="Ashok", last_name="Joshi", gender="M",
                 phone="9100000005", city="Mumbai", state="Maharashtra",
                 address="12, Andheri West, Mumbai"),
        ]

        parents = []
        for d in parent_data:
            user, created = User.objects.get_or_create(
                username=d["username"],
                defaults={**d, "role": "parent", "is_email_verified": True},
            )
            if created:
                user.set_password("parent@123")
                user.save()
            parents.append(user)
        return parents

    # ------------------------------------------------------------------
    # STUDENTS
    # ------------------------------------------------------------------

    def _create_students(self):
        student_data = [
            dict(username="rahul.gupta", email="rahul.gupta@student.abhyasacademy.in",
                 first_name="Rahul", last_name="Gupta", gender="M",
                 phone="9200000001", date_of_birth=date(2008, 3, 15),
                 city="Pune", state="Maharashtra",
                 address="7, Sadashiv Peth, Pune"),
            dict(username="anjali.singh", email="anjali.singh@student.abhyasacademy.in",
                 first_name="Anjali", last_name="Singh", gender="F",
                 phone="9200000002", date_of_birth=date(2007, 11, 22),
                 city="Pune", state="Maharashtra",
                 address="23, Aundh, Pune"),
            dict(username="vikram.patel", email="vikram.patel@student.abhyasacademy.in",
                 first_name="Vikram", last_name="Patel", gender="M",
                 phone="9200000003", date_of_birth=date(2007, 6, 8),
                 city="Nashik", state="Maharashtra",
                 address="88, Gangapur Road, Nashik"),
            dict(username="sneha.mishra", email="sneha.mishra@student.abhyasacademy.in",
                 first_name="Sneha", last_name="Mishra", gender="F",
                 phone="9200000004", date_of_birth=date(2008, 1, 30),
                 city="Pune", state="Maharashtra",
                 address="5, Baner Road, Pune"),
            dict(username="rohan.joshi", email="rohan.joshi@student.abhyasacademy.in",
                 first_name="Rohan", last_name="Joshi", gender="M",
                 phone="9200000005", date_of_birth=date(2007, 9, 17),
                 city="Mumbai", state="Maharashtra",
                 address="12, Andheri West, Mumbai"),
        ]

        students = []
        for d in student_data:
            user, created = User.objects.get_or_create(
                username=d["username"],
                defaults={**d, "role": "student", "is_email_verified": True},
            )
            if created:
                user.set_password("student@123")
                user.save()
            students.append(user)
        return students

    # ------------------------------------------------------------------
    # ADMISSIONS
    # ------------------------------------------------------------------

    def _create_admissions(self, students, parents, courses):
        from apps.admission.models import Admission

        configs = [
            # (student_idx, parent_idx, course_idx, status, adm_num, adm_sid, adm_type, fee)
            (0, 0, 0, "active",  "ADM2026101", "ABY2026101", "regular", Decimal("18000.00")),
            (1, 1, 1, "active",  "ADM2026102", "ABY2026102", "regular", Decimal("24000.00")),
            (2, 2, 2, "active",  "ADM2026103", "ABY2026103", "regular", Decimal("36000.00")),
            (3, 3, 3, "pending", "ADM2026104", "ABY2026104", "regular", Decimal("40000.00")),
            (4, 4, 0, "trial",   "ADM2026105", "ABY2026105", "trial",   Decimal("18000.00")),
        ]

        admissions = []
        for s_idx, p_idx, c_idx, status, adm_num, adm_sid, adm_type, fee in configs:
            student = students[s_idx]
            parent = parents[p_idx]
            course = courses[c_idx]

            # Use student as lookup key (OneToOneField) to avoid duplicate creation
            obj, _ = Admission.objects.get_or_create(
                student=student,
                defaults=dict(
                    parent=parent,
                    course=course,
                    admission_number=adm_num,
                    admission_student_id=adm_sid,
                    admission_type=adm_type,
                    status=status,
                    date_of_birth=student.date_of_birth or date(2008, 1, 1),
                    gender=student.gender or "M",
                    contact_number=student.phone or "9000000000",
                    email_address=student.email,
                    parent_name=f"{parent.first_name} {parent.last_name}",
                    parent_contact=parent.phone or "9000000000",
                    parent_email=parent.email,
                    permanent_address=student.address or "Pune, Maharashtra",
                    current_address=student.address or "Pune, Maharashtra",
                    city=student.city or "Pune",
                    state=student.state or "Maharashtra",
                    country="India",
                    pincode="411001",
                    previous_school="Bal Bharati Vidyalaya, Pune",
                    previous_grade_percentage=Decimal("75.50"),
                    total_fee=fee,
                    registration_fee=Decimal("1000.00"),
                    registration_paid=status in ("active", "trial"),
                    trial_start_date=date.today() if status == "trial" else None,
                    trial_end_date=date.today() + timedelta(days=2) if status == "trial" else None,
                ),
            )
            admissions.append(obj)
        return admissions

    # ------------------------------------------------------------------
    # ATTENDANCE
    # ------------------------------------------------------------------

    def _create_attendance(self, students, subjects):
        from apps.academics.models import Attendance

        today = date.today()
        statuses = ["present", "present", "present", "present", "absent", "late", "present"]

        count = 0
        for student in students:
            for subject in subjects[:4]:  # first 4 subjects
                for days_ago in range(14, 0, -1):
                    att_date = today - timedelta(days=days_ago)
                    if att_date.weekday() >= 6:  # skip Sundays
                        continue
                    status = statuses[days_ago % len(statuses)]
                    _, created = Attendance.objects.get_or_create(
                        student=student,
                        subject=subject,
                        date=att_date,
                        defaults=dict(status=status),
                    )
                    if created:
                        count += 1

    # ------------------------------------------------------------------
    # RESULTS
    # ------------------------------------------------------------------

    def _create_results(self, students, subjects):
        from apps.academics.models import TestResult

        result_sets = [
            # (test_type, days_ago, marks_per_student)
            ("unit",    30, [72, 85, 68, 90, 78]),
            ("midterm", 60, [65, 80, 74, 88, 70]),
            ("unit",    15, [80, 91, 77, 95, 82]),
        ]

        for subject in subjects[:4]:
            for test_type, days_ago, marks_list in result_sets:
                test_date = date.today() - timedelta(days=days_ago)
                for i, student in enumerate(students):
                    obtained = Decimal(str(marks_list[i]))
                    total = Decimal(str(subject.total_marks))
                    TestResult.objects.get_or_create(
                        student=student,
                        subject=subject,
                        test_type=test_type,
                        test_date=test_date,
                        defaults=dict(
                            obtained_marks=obtained,
                            total_marks=total,
                        ),
                    )

    # ------------------------------------------------------------------
    # LIBRARY BOOKS
    # ------------------------------------------------------------------

    def _create_books(self, subjects):
        from apps.library.models import LibraryBook

        subject_map = {s.code: s for s in subjects}

        books_data = [
            dict(book_code="BK001", accession_number="ACC001",
                 title="NCERT Mathematics Class 10",
                 author="NCERT", publisher="NCERT Publications",
                 publication_year=2022, total_copies=5, available_copies=4,
                 isbn="9788174506498", language="English",
                 description="Official NCERT textbook for Class 10 Mathematics.",
                 keywords="maths,class10,ncert,algebra,geometry",
                 pages=320, cost=Decimal("150.00"),
                 acquisition_date=date(2023, 6, 1),
                 subject=subject_map.get("C10-MATH")),
            dict(book_code="BK002", accession_number="ACC002",
                 title="NCERT Science Class 10",
                 author="NCERT", publisher="NCERT Publications",
                 publication_year=2022, total_copies=5, available_copies=5,
                 isbn="9788174506504", language="English",
                 description="Official NCERT textbook for Class 10 Science.",
                 keywords="science,class10,ncert,physics,chemistry,biology",
                 pages=280, cost=Decimal("130.00"),
                 acquisition_date=date(2023, 6, 1),
                 subject=subject_map.get("C10-SCI")),
            dict(book_code="BK003", accession_number="ACC003",
                 title="Concepts of Physics Vol 1 — H.C. Verma",
                 author="H.C. Verma", publisher="Bharati Bhawan",
                 publication_year=2020, total_copies=3, available_copies=2,
                 isbn="9788177091878", language="English",
                 description="Classic physics reference for JEE/NEET aspirants.",
                 keywords="physics,hcv,jee,neet,mechanics,optics",
                 pages=468, cost=Decimal("350.00"),
                 acquisition_date=date(2023, 7, 15),
                 subject=subject_map.get("C12-PHY")),
            dict(book_code="BK004", accession_number="ACC004",
                 title="Organic Chemistry — O.P. Tandon",
                 author="O.P. Tandon", publisher="G.R. Bathla Publications",
                 publication_year=2021, total_copies=4, available_copies=3,
                 language="English",
                 description="Comprehensive organic chemistry for NEET and JEE.",
                 keywords="chemistry,organic,neet,jee,reactions",
                 pages=512, cost=Decimal("280.00"),
                 acquisition_date=date(2023, 8, 10),
                 subject=subject_map.get("C12-CHEM")),
            dict(book_code="BK005", accession_number="ACC005",
                 title="Biology — Trueman's Objective",
                 author="M.P. Tyagi", publisher="Trueman Book Company",
                 publication_year=2022, total_copies=4, available_copies=4,
                 language="English",
                 description="MCQ-based biology reference for NEET preparation.",
                 keywords="biology,neet,mcq,botany,zoology",
                 pages=896, cost=Decimal("420.00"),
                 acquisition_date=date(2023, 9, 5),
                 subject=subject_map.get("NEET-BIO")),
            dict(book_code="BK006", accession_number="ACC006",
                 title="R.D. Sharma Mathematics Class 12",
                 author="R.D. Sharma", publisher="Dhanpat Rai Publications",
                 publication_year=2023, total_copies=3, available_copies=2,
                 language="English",
                 description="Detailed solutions and examples for Class 12 Mathematics.",
                 keywords="maths,class12,rdsharma,calculus,vectors",
                 pages=1200, cost=Decimal("550.00"),
                 acquisition_date=date(2024, 1, 10),
                 subject=subject_map.get("C12-MATH")),
        ]

        books = []
        for d in books_data:
            obj, _ = LibraryBook.objects.get_or_create(
                book_code=d["book_code"],
                defaults=d,
            )
            books.append(obj)
        return books

    # ------------------------------------------------------------------
    # LIBRARY MEMBERSHIPS
    # ------------------------------------------------------------------

    def _create_memberships(self, students):
        from apps.library.models import LibraryMembership

        for i, student in enumerate(students):
            LibraryMembership.objects.get_or_create(
                student=student,
                defaults=dict(
                    membership_number=f"LIB2026{str(i + 1).zfill(3)}",
                    membership_type="free",
                    status="active",
                    expiry_date=date.today() + timedelta(days=365),
                    books_borrowed_limit=5,
                    books_currently_borrowed=0,
                    total_fines=Decimal("0.00"),
                    fines_paid=Decimal("0.00"),
                ),
            )

    # ------------------------------------------------------------------
    # PAYMENTS
    # ------------------------------------------------------------------

    def _create_payments(self, students, admissions):
        from apps.payment.models import Payment

        payment_configs = [
            # (student_idx, amount, ptype, method, status, desc)
            (0, Decimal("18000.00"), "course_fee",   "upi",      "completed", "Annual course fee — Class 10"),
            (0, Decimal("1000.00"),  "registration",  "cash",     "completed", "Registration fee — Rahul Gupta"),
            (1, Decimal("24000.00"), "course_fee",   "net_banking", "completed", "Annual course fee — Class 12 Science"),
            (2, Decimal("36000.00"), "course_fee",   "cheque",   "completed", "Annual course fee — NEET Prep"),
            (2, Decimal("1000.00"),  "registration",  "cash",     "completed", "Registration fee — Vikram Patel"),
            (3, Decimal("1000.00"),  "registration",  "upi",      "pending",   "Registration fee — Sneha Mishra"),
            (4, Decimal("500.00"),   "admission_fee", "cash",     "completed", "Trial admission fee — Rohan Joshi"),
        ]

        for s_idx, amount, ptype, method, status, desc in payment_configs:
            student = students[s_idx]
            ref_id = f"REF{student.username.upper().replace('.','')}{ptype[:4].upper()}{uuid.uuid4().hex[:6].upper()}"
            Payment.objects.get_or_create(
                reference_id=ref_id,
                defaults=dict(
                    student=student,
                    payment_type=ptype,
                    amount=amount,
                    currency="INR",
                    status=status,
                    payment_method=method,
                    description=desc,
                    due_date=date.today() - timedelta(days=10),
                    completed_at=timezone.now() if status == "completed" else None,
                ),
            )

    # ------------------------------------------------------------------
    # ACCOUNTANT & LIBRARIAN
    # ------------------------------------------------------------------

    def _create_accountant_librarian(self):
        staff = [
            dict(username="accountant", email="accountant@abhyasacademy.in",
                 first_name="Mohan", last_name="Kulkarni", role="accountant",
                 gender="M", phone="9300000001", city="Pune", state="Maharashtra",
                 password="accountant@123"),
            dict(username="librarian", email="librarian@abhyasacademy.in",
                 first_name="Suman", last_name="Tiwari", role="librarian",
                 gender="F", phone="9300000002", city="Pune", state="Maharashtra",
                 password="librarian@123"),
        ]
        for d in staff:
            pwd = d.pop("password")
            user, created = User.objects.get_or_create(
                username=d["username"],
                defaults={**d, "is_email_verified": True},
            )
            if created:
                user.set_password(pwd)
                user.save()
