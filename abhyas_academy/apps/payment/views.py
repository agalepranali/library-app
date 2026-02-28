"""
Views for Payment module
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.utils import timezone
from django.conf import settings
from utils.payment import RazorpayPaymentGateway, verify_payment_and_update
from .models import Payment, FeeInstallment


class PaymentGatewayView(LoginRequiredMixin, TemplateView):
    """
    Payment gateway checkout view
    """
    login_url = 'login'
    template_name = 'payment/gateway.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        payment_id = kwargs.get('payment_id')
        payment = get_object_or_404(Payment, id=payment_id, student=self.request.user)
        
        gateway = RazorpayPaymentGateway()
        try:
            # Create Razorpay order
            from utils.payment import create_payment_order
            order = create_payment_order(payment)
            
            context['payment'] = payment
            context['order'] = order
            context['razorpay_key'] = settings.RAZORPAY_KEY_ID
        
        except Exception as e:
            context['error'] = str(e)
        
        return context


class PaymentCallbackView(View):
    """
    Handle payment callback from Razorpay
    """
    
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def post(self, request):
        """Process payment verification"""
        try:
            razorpay_payment_id = request.POST.get('razorpay_payment_id')
            razorpay_order_id = request.POST.get('razorpay_order_id')
            razorpay_signature = request.POST.get('razorpay_signature')
            payment_id = request.POST.get('payment_id')
            
            # Verify payment
            success, message, payment = verify_payment_and_update(
                razorpay_payment_id,
                razorpay_order_id,
                razorpay_signature,
                payment_id
            )
            
            if success:
                messages.success(request, "Payment successful!")
                return redirect('payment_success', payment_id=payment.id)
            else:
                messages.error(request, message)
                return redirect('payment_failed')
        
        except Exception as e:
            messages.error(request, f"Error processing payment: {str(e)}")
            return redirect('payment_failed')


class PaymentSuccessView(LoginRequiredMixin, TemplateView):
    """
    Payment success page
    """
    login_url = 'login'
    template_name = 'payment/success.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        payment_id = kwargs.get('payment_id')
        payment = get_object_or_404(Payment, id=payment_id, student=self.request.user)
        context['payment'] = payment
        return context


class PaymentHistoryView(LoginRequiredMixin, TemplateView):
    """
    View payment history
    """
    login_url = 'login'
    template_name = 'payment/history.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['payments'] = Payment.objects.filter(
            student=self.request.user
        ).order_by('-created_at')
        return context


class InstallmentView(LoginRequiredMixin, TemplateView):
    """
    View fee installments
    """
    login_url = 'login'
    template_name = 'payment/installments.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['installments'] = FeeInstallment.objects.filter(
            student=self.request.user
        ).order_by('installment_number')
        return context
