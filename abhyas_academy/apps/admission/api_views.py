"""
REST API Views for Admission
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Admission


class AdmissionListAPIView(APIView):
    """
    GET  /api/admission/ - list admissions (admin/teacher sees all, student sees own)
    PATCH /api/admission/<id>/ - update admission status (admin only)
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            user = request.user
            role = getattr(user, 'role', 'student')

            if role == 'student':
                try:
                    admission = Admission.objects.get(student=user)
                    return Response([self._serialize(admission)])
                except Admission.DoesNotExist:
                    return Response([])
            elif role == 'parent':
                admissions = Admission.objects.filter(parent=user)
            else:
                admissions = Admission.objects.all()

            return Response([self._serialize(a) for a in admissions])
        except Exception as e:
            import traceback
            print(f"ERROR in AdmissionListAPIView.get: {str(e)}")
            traceback.print_exc()
            return Response({'error': f'Failed to fetch admissions: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self, request):
        """POST /api/admission/ - submit a new admission application"""
        user = request.user
        data = request.data
        
        try:
            from apps.academics.models import Course
            from apps.accounts.models import User as UserModel
            from utils.helpers import generate_student_id, generate_login_id, generate_password
            from django.utils import timezone
            import uuid
            import random

            course = get_object_or_404(Course, id=data.get('course_id'))
            
            # If logged in as student, use that user
            student_user = None
            if user.is_authenticated and user.role == 'student':
                student_user = user
            else:
                # Try to find or create student user based on email
                email = data.get('email', f"temp_{uuid.uuid4().hex[:8]}@example.com")
                student_user = UserModel.objects.filter(email=email, role='student').first()
                if not student_user:
                    first_name = data.get('first_name', 'Student')
                    last_name = data.get('last_name', 'User')
                    username = generate_login_id(first_name, last_name)
                    password = generate_password()
                    student_user = UserModel.objects.create_user(
                        username=username,
                        email=email,
                        password=password,
                        first_name=first_name,
                        last_name=last_name,
                        role='student'
                    )

            # Create admission record with all required fields
            admission = Admission.objects.create(
                student=student_user,
                parent=user if user.role == 'parent' else None,
                course=course,
                admission_type=data.get('admission_type', 'regular'),
                admission_number=f"ADM{timezone.now().strftime('%Y%m%d%H%M%S')}{random.randint(10,99)}",
                admission_student_id=generate_student_id(),
                date_of_birth=data.get('date_of_birth', '2000-01-01'),
                gender=data.get('gender', 'O'),
                contact_number=data.get('phone', student_user.username[:10]),
                email_address=student_user.email,
                permanent_address=data.get('address', 'Not Provided'),
                city=data.get('city', 'Akola'),
                state=data.get('state', 'Maharashtra'),
                pincode=data.get('pincode', '444001'),
                previous_school=data.get('previous_school', 'N/A'),
                total_fee=course.annual_fee or 0,
                status='pending'
            )
            
            return Response({
                'message': 'Admission application submitted successfully.',
                'id': str(admission.id),
                'admission_number': admission.admission_number,
                'student_id': admission.admission_student_id
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def _serialize(self, a):
        try:
            # Get student name from related User object
            student_name = 'Unknown Student'
            if a.student:
                student_name = f"{a.student.first_name} {a.student.last_name}".strip() or a.student.username
            
            # Build course data safely
            course_data = None
            if a.course:
                try:
                    course_data = {
                        'id': str(a.course.id),
                        'name': a.course.name or 'Unknown',
                        'code': a.course.code or 'N/A',
                        'level': a.course.level or 'N/A',
                        'annual_fee': str(a.course.annual_fee or 0),
                    }
                except Exception as e:
                    print(f"Error serializing course {a.course.id}: {str(e)}")
                    course_data = None
            
            return {
                'id': str(a.id),
                'first_name': a.student.first_name if a.student else '',
                'last_name': a.student.last_name if a.student else '',
                'student_name': student_name,
                'email_address': a.email_address or 'N/A',
                'course_name': a.course.name if a.course else 'N/A',
                'course': course_data,
                'status': a.status or 'pending',
                'admission_type': a.admission_type or 'regular',
                'admission_date': str(a.admission_date),
                'contact_number': a.contact_number or 'N/A',
                'total_fee': str(a.total_fee or 0),
                'admission_number': a.admission_number or 'N/A',
                'admission_student_id': a.admission_student_id or 'N/A',
            }
        except Exception as e:
            print(f"Error serializing admission {getattr(a, 'id', 'UNKNOWN')}: {str(e)}")
            return {
                'id': str(getattr(a, 'id', 'unknown')),
                'error': 'Failed to serialize admission data',
                'details': str(e)
            }


class AdmissionDetailAPIView(APIView):
    """PATCH /api/admission/<id>/ - approve/reject
       DELETE /api/admission/<id>/ - delete admission (admin only)"""
    permission_classes = [IsAuthenticated]

    def patch(self, request, admission_id):
        user = request.user
        role = getattr(user, 'role', 'student')
        if role not in ('admin',) and not user.is_staff:
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        admission = get_object_or_404(Admission, id=admission_id)
        new_status = request.data.get('status')
        if new_status:
            admission.status = new_status
        rejection_reason = request.data.get('rejection_reason')
        if rejection_reason:
            admission.rejection_reason = rejection_reason
        admission.save()
        return Response({'message': 'Admission updated.', 'status': admission.status})

    def delete(self, request, admission_id):
        user = request.user
        role = getattr(user, 'role', 'student')
        if role not in ('admin',) and not user.is_staff:
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        admission = get_object_or_404(Admission, id=admission_id)
        admission.delete()
        return Response({'message': 'Admission deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)
