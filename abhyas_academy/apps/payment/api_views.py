"""
REST API Views for Payment
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Payment
from django.utils import timezone
import uuid


class PaymentListAPIView(APIView):
    """GET /api/payments/ - list payments (own for student, all for admin)"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        role = getattr(user, 'role', 'student')

        if role == 'student':
            payments = Payment.objects.filter(student=user)
        else:
            payments = Payment.objects.all()

        data = []
        for p in payments.select_related('student')[:100]:
            data.append({
                'id': str(p.id),
                'student': p.student.get_full_name() or p.student.username,
                'payment_type': p.payment_type,
                'amount': str(p.amount),
                'currency': p.currency,
                'status': p.status,
                'payment_method': p.payment_method,
                'reference_id': p.reference_id,
                'description': p.description,
                'due_date': p.due_date,
                'completed_at': p.completed_at,
                'created_at': p.created_at,
            })
        return Response(data)


class PaymentDetailAPIView(APIView):
    """GET /api/payments/<id>/"""
    permission_classes = [IsAuthenticated]

    def get(self, request, payment_id):
        payment = get_object_or_404(Payment, id=payment_id)
        # Only allow student to see their own payments
        if getattr(request.user, 'role', '') == 'student' and payment.student != request.user:
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        return Response({
            'id': str(payment.id),
            'student': payment.student.get_full_name() or payment.student.username,
            'payment_type': payment.payment_type,
            'amount': str(payment.amount),
            'currency': payment.currency,
            'status': payment.status,
            'payment_method': payment.payment_method,
            'reference_id': payment.reference_id,
            'description': payment.description,
            'due_date': payment.due_date,
            'completed_at': payment.completed_at,
        })


class PaymentInitiateAPIView(APIView):
    """POST /api/payments/initiate/"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        amount = request.data.get('amount')
        payment_type = request.data.get('payment_type', 'course_fee')
        description = request.data.get('description', '')

        if not amount:
            return Response({'error': 'Amount is required.'}, status=status.HTTP_400_BAD_REQUEST)

        # Create a pending payment
        payment = Payment.objects.create(
            student=user,
            payment_type=payment_type,
            amount=amount,
            reference_id=f'REF-{uuid.uuid4().hex[:10].upper()}',
            description=description,
            status='initiated',
        )
        return Response({
            'message': 'Payment initiated.',
            'payment_id': str(payment.id),
            'reference_id': payment.reference_id,
            'amount': str(payment.amount),
        })


class PaymentVerifyAPIView(APIView):
    """POST /api/payments/verify/"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        payment_id = request.data.get('payment_id')
        razorpay_payment_id = request.data.get('razorpay_payment_id')
        razorpay_order_id = request.data.get('razorpay_order_id')

        if not payment_id:
            return Response({'error': 'payment_id is required.'}, status=status.HTTP_400_BAD_REQUEST)

        payment = get_object_or_404(Payment, id=payment_id)
        payment.status = 'completed'
        payment.razorpay_payment_id = razorpay_payment_id
        payment.razorpay_order_id = razorpay_order_id
        from django.utils import timezone
        payment.completed_at = timezone.now()
        payment.save()

        return Response({'message': 'Payment verified.', 'status': 'completed'})


class PaymentUpdateAPIView(APIView):
    """
    PATCH /api/payments/<id>/update/ - update payment (Admin only)
    """
    permission_classes = [IsAuthenticated]

    def patch(self, request, payment_id):
        if not (request.user.is_staff or getattr(request.user, 'role', '') == 'admin'):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        
        payment = get_object_or_404(Payment, id=payment_id)
        data = request.data
        
        if 'status' in data:
            payment.status = data['status']
            if data['status'] == 'completed' and not payment.completed_at:
                payment.completed_at = timezone.now()
        
        if 'amount' in data: payment.amount = data['amount']
        if 'description' in data: payment.description = data['description']
        if 'payment_method' in data: payment.payment_method = data['payment_method']
        if 'reference_id' in data: payment.reference_id = data['reference_id']
        
        payment.save()
        return Response({'message': 'Payment updated successfully.'})
