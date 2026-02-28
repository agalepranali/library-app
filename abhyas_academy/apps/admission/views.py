"""
Views for Admission module
"""

from django.shortcuts import render, redirect
from django.views import View
from django.views.generic import TemplateView, DetailView, ListView
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from apps.academics.models import Course
from apps.payment.models import Payment
from utils.helpers import (
    generate_student_id, generate_login_id, generate_password,
    send_admission_confirmation_email, export_admissions_to_excel
)
from utils.payment import create_payment_order
from .models import Admission, AdmissionPayment
from .forms import AdmissionForm

User = get_user_model()


class AdmissionFormView(TemplateView):
    """
    Online admission form view
    """
    template_name = 'admission/form.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['courses'] = Course.objects.filter(is_active=True)
        context['form'] = AdmissionForm()
        return context
    
    def post(self, request, *args, **kwargs):
        """
        Handle admission form submission
        """
        form = AdmissionForm(request.POST, request.FILES)
        
        if form.is_valid():
            try:
                # Collect form data
                student_name = request.POST.get('student_name', '').strip().split()
                first_name = student_name[0] if student_name else'Student'
                last_name = ' '.join(student_name[1:]) if len(student_name) > 1 else 'User'
                
                course_id = request.POST.get('course')
                course = Course.objects.get(id=course_id)
                is_trial = request.POST.get('trial_period') == 'on'
                
                # Generate credentials
                student_id = generate_student_id()
                login_id = generate_login_id(first_name, last_name)
                password = generate_password()
                
                # Create user account
                user = User.objects.create_user(
                    username=login_id,
                    email=form.cleaned_data['email_address'],
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    role='student'
                )
                
                # Create admission record
                admission = Admission.objects.create(
                    student=user,
                    admission_type='trial' if is_trial else 'regular',
                    course=course,
                    student_id=student_id,
                    admission_number=f"ADM{timezone.now().strftime('%Y%m%d%H%M%S')}",
                    date_of_birth=form.cleaned_data['date_of_birth'],
                    gender=form.cleaned_data['gender'],
                    contact_number=form.cleaned_data['contact_number'],
                    email_address=form.cleaned_data['email_address'],
                    permanent_address=form.cleaned_data['permanent_address'],
                    current_address=form.cleaned_data.get('current_address', ''),
                    city=form.cleaned_data['city'],
                    state=form.cleaned_data['state'],
                    pincode=form.cleaned_data['pincode'],
                    previous_school=form.cleaned_data['previous_school'],
                    previous_board=form.cleaned_data.get('previous_board', ''),
                    previous_grade_percentage=form.cleaned_data.get('previous_grade_percentage'),
                    special_requirements=form.cleaned_data.get('special_requirements', ''),
                    parent_name=form.cleaned_data.get('parent_name', ''),
                    parent_contact=form.cleaned_data.get('parent_contact', ''),
                    parent_email=form.cleaned_data.get('parent_email', ''),
                    total_fee=course.annual_fee,
                    registration_fee=course.annual_fee * 0.1,
                )
                
                # If trial period
                if is_trial:
                    admission.trial_start_date = timezone.now().date()
                    admission.trial_end_date = (timezone.now() + timedelta(days=2)).date()
                    admission.save()
                
                # Create admission payment record
                admission_payment = AdmissionPayment.objects.create(
                    admission=admission,
                    amount=admission.registration_fee,
                    payment_method='online',
                    due_date=timezone.now().date() + timedelta(days=7),
                )
                
                # Create payment order
                try:
                    order = create_payment_order(admission_payment)
                    
                    # Send confirmation email
                    payment_url = request.build_absolute_uri(reverse('payment_gateway', args=[admission_payment.id]))
                    send_admission_confirmation_email(admission, payment_url)
                    
                    # Store credentials in session
                    request.session['admission_success'] = {
                        'student_id': student_id,
                        'login_id': login_id,
                        'password': password,
                        'email': admission.email_address,
                    }
                    
                    messages.success(request, "Admission application submitted successfully!")
                    return redirect('admission_success')
                
                except Exception as e:
                    messages.error(request, f"Error processing payment: {str(e)}")
                    return redirect('admission_form')
            
            except Exception as e:
                messages.error(request, f"Error processing admission: {str(e)}")
                return render(request, 'admission/form.html', {'form': form, 'error': str(e)})
        
        context = self.get_context_data()
        context['form'] = form
        return render(request, self.template_name, context)


class AdmissionSuccessView(TemplateView):
    """
    Admissioon success page
    """
    template_name = 'admission/success.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['credentials'] = self.request.session.get('admission_success', {})
        return context


class AdmissionListView(ListView):
    """
    Admin view to list all admissions
    """
    model = Admission
    template_name = 'admission/admin_list.html'
    context_object_name = 'admissions'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = Admission.objects.all().order_by('-admission_date')
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset
