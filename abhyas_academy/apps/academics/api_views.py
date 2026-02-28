"""
REST API Views for Academics (Courses, Subjects, Attendance, Results)
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Course, Subject, Attendance, TestResult


class CourseListAPIView(APIView):
    """GET /api/courses/ - list all active courses"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        courses = Course.objects.filter(is_active=True).values(
            'id', 'code', 'name', 'level', 'medium', 'description',
            'duration_months', 'total_seats', 'available_seats',
            'annual_fee', 'monthly_fee'
        )
        return Response(list(courses))


class CourseDetailAPIView(APIView):
    """GET /api/courses/<id>/ - course detail"""
    permission_classes = [IsAuthenticated]

    def get(self, request, course_id):
        course = get_object_or_404(Course, id=course_id)
        return Response({
            'id': str(course.id),
            'code': course.code,
            'name': course.name,
            'level': course.level,
            'medium': course.medium,
            'description': course.description,
            'duration_months': course.duration_months,
            'total_seats': course.total_seats,
            'available_seats': course.available_seats,
            'annual_fee': str(course.annual_fee),
            'monthly_fee': str(course.monthly_fee) if course.monthly_fee else None,
        })


class CourseSubjectsAPIView(APIView):
    """GET /api/courses/<id>/subjects/ - list subjects for a course"""
    permission_classes = [IsAuthenticated]

    def get(self, request, course_id):
        subjects = Subject.objects.filter(
            course__id=course_id, is_active=True
        ).values('id', 'code', 'name', 'subject_type', 'total_marks', 'passing_marks')
        return Response(list(subjects))


class AttendanceListAPIView(APIView):
    """
    GET  /api/attendance/          - teacher/admin: all attendance
    POST /api/attendance/          - mark attendance
    GET  /api/attendance/student/  - student's own attendance
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        role = getattr(user, 'role', 'student')

        if role == 'student':
            records = Attendance.objects.filter(student=user).select_related('subject')
        else:
            records = Attendance.objects.all().select_related('subject', 'student')

        data = []
        for r in records:
            data.append({
                'id': str(r.id),
                'student': r.student.get_full_name() or r.student.username,
                'subject': r.subject.name,
                'date': r.date,
                'status': r.status,
                'notes': r.notes,
            })
        return Response(data)

    def post(self, request):
        user = request.user
        role = getattr(user, 'role', 'student')
        if role not in ('teacher', 'admin') and not user.is_staff:
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        # Expect: { student_id, subject_id, date, status, notes }
        from apps.accounts.models import User as UserModel
        try:
            student = UserModel.objects.get(id=request.data['student_id'])
            subject = Subject.objects.get(id=request.data['subject_id'])
        except (UserModel.DoesNotExist, Subject.DoesNotExist, KeyError) as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        record, created = Attendance.objects.update_or_create(
            student=student,
            subject=subject,
            date=request.data.get('date'),
            defaults={
                'status': request.data.get('status', 'present'),
                'notes': request.data.get('notes', ''),
                'marked_by': user,
            }
        )
        return Response({'message': 'Attendance saved.', 'created': created})


class StudentAttendanceAPIView(APIView):
    """GET /api/attendance/student/ - current user's attendance"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        records = Attendance.objects.filter(student=request.user).select_related('subject')
        total = records.count()
        present = records.filter(status='present').count()
        percentage = round((present / total * 100), 1) if total > 0 else 0

        data = []
        for r in records:
            data.append({
                'id': str(r.id),
                'subject': r.subject.name,
                'date': r.date,
                'status': r.status,
            })
        return Response(data)


class ResultListAPIView(APIView):
    """GET /api/results/ - all results (teacher/admin)"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        role = getattr(user, 'role', 'student')
        if role == 'student':
            results = TestResult.objects.filter(student=user)
        else:
            results = TestResult.objects.all()

        data = []
        for r in results.select_related('subject', 'student'):
            data.append({
                'id': str(r.id),
                'student': r.student.get_full_name() or r.student.username,
                'subject': r.subject.name,
                'test_type': r.test_type,
                'test_date': r.test_date,
                'obtained_marks': str(r.obtained_marks),
                'total_marks': str(r.total_marks),
                'percentage': str(r.percentage),
                'grade': r.grade,
                'remarks': r.remarks,
            })
        return Response(data)

    def post(self, request):
        user = request.user
        role = getattr(user, 'role', 'student')
        if role not in ('teacher', 'admin') and not user.is_staff:
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        from apps.accounts.models import User as UserModel
        try:
            student = UserModel.objects.get(id=request.data['student_id'])
            subject = Subject.objects.get(id=request.data['subject_id'])
        except (UserModel.DoesNotExist, Subject.DoesNotExist, KeyError) as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        result = TestResult.objects.create(
            student=student,
            subject=subject,
            test_type=request.data.get('test_type', 'unit'),
            test_date=request.data.get('test_date'),
            obtained_marks=request.data.get('obtained_marks', 0),
            total_marks=request.data.get('total_marks', 100),
            remarks=request.data.get('remarks', ''),
        )
        return Response({'message': 'Result saved.', 'id': str(result.id)})


class StudentResultsAPIView(APIView):
    """GET /api/results/student/ - current user's results"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        results = TestResult.objects.filter(student=request.user).select_related('subject')
        data = []
        for r in results:
            data.append({
                'id': str(r.id),
                'subject': r.subject.name,
                'test_type': r.test_type,
                'test_date': r.test_date,
                'obtained_marks': str(r.obtained_marks),
                'total_marks': str(r.total_marks),
                'percentage': str(r.percentage),
                'grade': r.grade,
            })
        return Response(data)


class StudentListAPIView(APIView):
    """GET /api/students/ - list all students"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from apps.accounts.models import User as UserModel
        students = UserModel.objects.filter(role='student').values(
            'id', 'username', 'email', 'first_name', 'last_name', 'is_active'
        )
        return Response(list(students))
