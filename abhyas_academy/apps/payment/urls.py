"""
URL Configuration for Payment module
"""

from django.urls import path
from . import views

urlpatterns = [
    path('gateway/<uuid:payment_id>/', views.PaymentGatewayView.as_view(), name='payment_gateway'),
    path('callback/', views.PaymentCallbackView.as_view(), name='payment_callback'),
    path('success/<uuid:payment_id>/', views.PaymentSuccessView.as_view(), name='payment_success'),
    path('history/', views.PaymentHistoryView.as_view(), name='payment_history'),
    path('installments/', views.InstallmentView.as_view(), name='installments'),
]
