"""
Razorpay Payment Gateway Integration
"""

try:
    import razorpay
except ImportError:
    razorpay = None
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


class RazorpayPaymentGateway:
    """
    Handler for Razorpay payment operations
    """
    
    def __init__(self):
        """Initialize Razorpay client"""
        if razorpay is None:
            raise ImproperlyConfigured("razorpay library is not installed")

        if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
            raise ImproperlyConfigured(
                'RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET settings are required'
            )
        
        self.client = razorpay.Client(
            auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
        )
    
    def create_order(self, amount, payment_id, description=""):
        """
        Create Razorpay order
        
        Args:
            amount: Amount in paise (100 paise = 1 rupee)
            payment_id: Unique payment identifier
            description: Order description
        
        Returns:
            Order dict with order_id
        """
        try:
            order_data = {
                'amount': amount * 100,  # Convert to paise
                'currency': 'INR',
                'receipt': str(payment_id),
                'description': description,
                'notes': {
                    'reference_id': str(payment_id)
                }
            }
            
            order = self.client.order.create(data=order_data)
            return order
        
        except Exception as e:
            raise Exception(f"Error creating Razorpay order: {str(e)}")
    
    def verify_signature(self, razorpay_order_id, razorpay_payment_id, razorpay_signature):
        """
        Verify Razorpay payment signature
        
        Args:
            razorpay_order_id: Order ID from Razorpay
            razorpay_payment_id: Payment ID from Razorpay
            razorpay_signature: Signature from Razorpay
        
        Returns:
            Boolean indicating signature validity
        """
        try:
            self.client.utility.verify_payment_signature({
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': razorpay_payment_id,
                'razorpay_signature': razorpay_signature
            })
            return True
        except razorpay.BadRequestError:
            return False
        except Exception as e:
            raise Exception(f"Error verifying signature: {str(e)}")
    
    def fetch_payment(self, payment_id):
        """
        Fetch payment details from Razorpay
        
        Args:
            payment_id: Razorpay payment ID
        
        Returns:
            Payment details dict
        """
        try:
            payment = self.client.payment.fetch(payment_id)
            return payment
        except Exception as e:
            raise Exception(f"Error fetching payment: {str(e)}")
    
    def process_refund(self, payment_id, amount=None):
        """
        Process refund for a payment
        
        Args:
            payment_id: Razorpay payment ID to refund
            amount: Refund amount in paise (None for full refund)
        
        Returns:
            Refund details dict
        """
        try:
            refund_data = {'receipt': f"refund_{payment_id}"}
            if amount:
                refund_data['amount'] = amount * 100
            
            refund = self.client.payment.refund(payment_id, refund_data)
            return refund
        except Exception as e:
            raise Exception(f"Error processing refund: {str(e)}")


def create_payment_order(admission_payment):
    """
    Create payment order in Razorpay
    
    Args:
        admission_payment: AdmissionPayment instance
    
    Returns:
        Order data with order_id
    """
    gateway = RazorpayPaymentGateway()
    
    try:
        order = gateway.create_order(
            amount=float(admission_payment.amount),
            payment_id=str(admission_payment.id),
            description=f"Admission Fee - {admission_payment.admission.student.username}"
        )
        
        # Store Razorpay order ID
        admission_payment.razorpay_order_id = order['id']
        admission_payment.payment_status = 'initiated'
        admission_payment.save()
        
        return order
    
    except Exception as e:
        print(f"Payment order creation failed: {str(e)}")
        raise


def verify_payment_and_update(razorpay_payment_id, razorpay_order_id, razorpay_signature, payment_id):
    """
    Verify payment signature and update payment status
    
    Args:
        razorpay_payment_id: Payment ID from Razorpay
        razorpay_order_id: Order ID from Razorpay
        razorpay_signature: Signature from Razorpay
        payment_id: Our internal payment ID
    
    Returns:
        Tuple (success: bool, message: str, payment_obj: Payment/None)
    """
    from apps.payment.models import Payment
    from django.utils import timezone
    
    gateway = RazorpayPaymentGateway()
    
    try:
        # Verify signature
        is_valid = gateway.verify_signature(
            razorpay_order_id,
            razorpay_payment_id,
            razorpay_signature
        )
        
        if not is_valid:
            return False, "Invalid payment signature", None
        
        # Fetch payment from Razorpay to confirm
        payment_details = gateway.fetch_payment(razorpay_payment_id)
        
        if payment_details['status'] != 'captured':
            return False, f"Payment status is {payment_details['status']}", None
        
        # Update our payment record
        payment = Payment.objects.get(id=payment_id)
        payment.razorpay_payment_id = razorpay_payment_id
        payment.razorpay_order_id = razorpay_order_id
        payment.razorpay_signature = razorpay_signature
        payment.status = 'completed'
        payment.completed_at = timezone.now()
        payment.save()
        
        return True, "Payment successful", payment
    
    except Payment.DoesNotExist:
        return False, "Payment not found in system", None
    except Exception as e:
        return False, f"Error processing payment: {str(e)}", None
