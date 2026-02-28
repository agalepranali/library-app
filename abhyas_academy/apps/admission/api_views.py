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
        user = request.user
        role = getattr(user, 'role', 'student')

        if role == 'student':
            try:
                admission = Admission.objects.get(student=user)
                return Response(self._serialize(admission))
            except Admission.DoesNotExist:
                return Response(None)
        elif role == 'parent':
            admissions = Admission.objects.filter(parent=user)
        else:
            admissions = Admission.objects.all()

        return Response([self._serialize(a) for a in admissions])

    def _serialize(self, a):
        return {
            'id': str(a.id),
            'admission_number': a.admission_number,
            'student': a.student.get_full_name() or a.student.username,
            'admission_student_id': getattr(a, 'admission_student_id', None),
            'course': {
                'id': str(a.course.id),
                'name': a.course.name,
                'code': a.course.code,
                'level': a.course.level,
                'annual_fee': str(a.course.annual_fee),
            } if a.course else None,
            'status': a.status,
            'admission_type': a.admission_type,
            'admission_date': a.admission_date,
            'contact_number': a.contact_number,
            'email_address': a.email_address,
            'total_fee': str(a.total_fee),
        }


class AdmissionDetailAPIView(APIView):
    """PATCH /api/admission/<id>/ - approve/reject"""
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
