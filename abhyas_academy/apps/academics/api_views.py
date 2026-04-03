"""
REST API Views for Academics (Courses, Subjects, Attendance, Results)
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import Course, Subject, Attendance, TestResult, Syllabus, Note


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

    def post(self, request):
        """POST /api/courses/ - create a new course (Admin only)"""
        user = request.user
        role = getattr(user, 'role', 'student')
        if role != 'admin' and not user.is_staff:
            return Response({'error': 'Permission denied. Admin only.'}, status=status.HTTP_403_FORBIDDEN)

        data = request.data
        try:
            course = Course.objects.create(
                code=data.get('code'),
                name=data.get('name'),
                level=data.get('level', 'other'),
                medium=data.get('medium', 'english'),
                description=data.get('description', ''),
                duration_months=data.get('duration_months', 12),
                total_seats=data.get('total_seats', 0),
                available_seats=data.get('total_seats', 0),
                annual_fee=data.get('annual_fee', 0),
                monthly_fee=data.get('monthly_fee'),
                is_active=True
            )
            return Response({
                'message': 'Course created successfully.',
                'id': str(course.id),
                'name': course.name
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class CourseDetailAPIView(APIView):
    """
    GET    /api/courses/<id>/ - course detail
    PATCH  /api/courses/<id>/ - update course (Admin only)
    DELETE /api/courses/<id>/ - delete course (Admin only)
    """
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
            'is_active': course.is_active,
        })

    def patch(self, request, course_id):
        user = request.user
        role = getattr(user, 'role', 'student')
        if role != 'admin' and not user.is_staff:
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        course = get_object_or_404(Course, id=course_id)
        data = request.data

        # Update fields if provided
        fields = ['code', 'name', 'level', 'medium', 'description', 'duration_months', 'total_seats', 'annual_fee', 'is_active']
        for field in fields:
            if field in data:
                setattr(course, field, data[field])
        
        course.save()
        return Response({'message': 'Course updated successfully.', 'id': str(course.id)})

    def delete(self, request, course_id):
        user = request.user
        role = getattr(user, 'role', 'student')
        if role != 'admin' and not user.is_staff:
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        course = get_object_or_404(Course, id=course_id)
        course.delete()
        return Response({'message': 'Course deleted successfully.'})


class CourseSubjectsAPIView(APIView):
    """GET /api/courses/<id>/subjects/ - list subjects for a course"""
    permission_classes = [IsAuthenticated]

    def get(self, request, course_id):
        subjects = Subject.objects.filter(
            course__id=course_id, is_active=True
        ).values('id', 'code', 'name', 'subject_type', 'total_marks', 'passing_marks')
        return Response(list(subjects))


class SubjectListAPIView(APIView):
    """GET /api/subjects/ - list all active subjects (for dropdowns)"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        subjects = Subject.objects.filter(is_active=True).values(
            'id', 'code', 'name', 'course'
        )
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
        # return both the raw records and some summary metrics; frontend previously
        # only looked at `attendance.percentage`, so keeping that field avoids any
        # breakage.  older code that iterates over the list will still work using
        # `attendance.records` if we update it accordingly.
        return Response({
            'records': data,
            'total': total,
            'present': present,
            'percentage': percentage,
        })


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


class SyllabusListAPIView(APIView):
    """
    GET  /api/academics/syllabi/ - list all syllabi
    POST /api/academics/syllabi/ - create new syllabus (Admin only)
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        syllabi = Syllabus.objects.all().select_related('course')
        data = []
        for s in syllabi:
            data.append({
                'id': str(s.id),
                'course_id': str(s.course.id),
                'course_name': s.course.name,
                'pdf_url': s.pdf_file.url if s.pdf_file else None,
                'content': s.content,
                'version': s.version,
                'effective_from': s.effective_from,
            })
        return Response(data)

    def post(self, request):
        if not (request.user.is_staff or getattr(request.user, 'role', '') == 'admin'):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        
        data = request.data
        try:
            course = get_object_or_404(Course, id=data.get('course_id'))
            syllabus = Syllabus.objects.create(
                course=course,
                pdf_file=request.FILES.get('pdf_file'),
                content=data.get('content', ''),
                version=data.get('version', '1.0'),
                effective_from=data.get('effective_from', timezone.now().date())
            )
            return Response({'message': 'Syllabus created.', 'id': str(syllabus.id)}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class SyllabusDetailAPIView(APIView):
    """
    GET    /api/academics/syllabi/<id>/
    PATCH  /api/academics/syllabi/<id>/ - update (Admin only)
    DELETE /api/academics/syllabi/<id>/ - delete (Admin only)
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, syllabus_id):
        s = get_object_or_404(Syllabus, id=syllabus_id)
        return Response({
            'id': str(s.id),
            'course_id': str(s.course.id),
            'course_name': s.course.name,
            'pdf_url': s.pdf_file.url if s.pdf_file else None,
            'content': s.content,
            'version': s.version,
            'effective_from': s.effective_from,
        })

    def patch(self, request, syllabus_id):
        if not (request.user.is_staff or getattr(request.user, 'role', '') == 'admin'):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        
        s = get_object_or_404(Syllabus, id=syllabus_id)
        data = request.data
        
        if 'content' in data: s.content = data['content']
        if 'version' in data: s.version = data['version']
        if 'effective_from' in data: s.effective_from = data['effective_from']
        if 'pdf_file' in request.FILES: s.pdf_file = request.FILES['pdf_file']
        
        s.save()
        return Response({'message': 'Syllabus updated.'})

    def delete(self, request, syllabus_id):
        if not (request.user.is_staff or getattr(request.user, 'role', '') == 'admin'):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        
        s = get_object_or_404(Syllabus, id=syllabus_id)
        s.delete()
        return Response({'message': 'Syllabus deleted.'})


class NoteListAPIView(APIView):
    """
    GET  /api/academics/notes/ - list all notes
    POST /api/academics/notes/ - create new note (Admin/Teacher)
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        notes = Note.objects.all().select_related('subject')
        data = []
        for n in notes:
            data.append({
                'id': str(n.id),
                'subject_id': str(n.subject.id),
                'subject_name': n.subject.name,
                'title': n.title,
                'content_type': n.content_type,
                'file_url': n.file.url if n.file else None,
                'external_link': n.external_link,
                'is_published': n.is_published,
            })
        return Response(data)

    def post(self, request):
        user = request.user
        role = getattr(user, 'role', 'student')
        if role not in ('admin', 'teacher') and not user.is_staff:
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        
        data = request.data
        try:
            subject = get_object_or_404(Subject, id=data.get('subject_id'))
            note = Note.objects.create(
                subject=subject,
                title=data.get('title'),
                content_type=data.get('content_type', 'pdf'),
                description=data.get('description', ''),
                file=request.FILES.get('file'),
                external_link=data.get('external_link', ''),
                uploaded_by=user,
                is_published=data.get('is_published', 'true').lower() == 'true'
            )
            return Response({'message': 'Note created.', 'id': str(note.id)}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class NoteDetailAPIView(APIView):
    """
    GET    /api/academics/notes/<id>/
    PATCH  /api/academics/notes/<id>/ - update
    DELETE /api/academics/notes/<id>/ - delete
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, note_id):
        n = get_object_or_404(Note, id=note_id)
        return Response({
            'id': str(n.id),
            'subject_id': str(n.subject.id),
            'subject_name': n.subject.name,
            'title': n.title,
            'content_type': n.content_type,
            'description': n.description,
            'file_url': n.file.url if n.file else None,
            'external_link': n.external_link,
            'is_published': n.is_published,
        })

    def patch(self, request, note_id):
        n = get_object_or_404(Note, id=note_id)
        # Check permissions: Admin or owner (teacher)
        if not (request.user.is_staff or getattr(request.user, 'role', '') == 'admin' or n.uploaded_by == request.user):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
            
        data = request.data
        fields = ['title', 'content_type', 'description', 'external_link', 'is_published']
        for f in fields:
            if f in data:
                val = data[f]
                if f == 'is_published': val = val.lower() == 'true' if isinstance(val, str) else bool(val)
                setattr(n, f, val)
        
        if 'file' in request.FILES: n.file = request.FILES['file']
        
        n.save()
        return Response({'message': 'Note updated.'})

    def delete(self, request, note_id):
        n = get_object_or_404(Note, id=note_id)
        if not (request.user.is_staff or getattr(request.user, 'role', '') == 'admin' or n.uploaded_by == request.user):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        
        n.delete()
        return Response({'message': 'Note deleted.'})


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
