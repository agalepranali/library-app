"""
Views for Authentication & Accounts
"""

from django.shortcuts import render, redirect
from django.views import View
from django.views.generic import TemplateView, UpdateView
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.urls import reverse_lazy
from .forms import LoginForm, CustomUserChangeForm
from .models import User


class LoginView(View):
    """
    User login view
    """
    template_name = 'accounts/login.html'
    
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        form = LoginForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        form = LoginForm(request.POST)
        if form.is_valid():
            username_or_email = form.cleaned_data['username_or_email']
            password = form.cleaned_data['password']
            
            # Try to authenticate with username first, then email
            user = authenticate(request, username=username_or_email, password=password)
            if user is None:
                # Try with email
                try:
                    user_obj = User.objects.get(email=username_or_email)
                    user = authenticate(request, username=user_obj.username, password=password)
                except User.DoesNotExist:
                    user = None
            
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome {user.first_name or user.username}!")
                return redirect('dashboard')
            else:
                messages.error(request, "Invalid username/email or password.")
        
        return render(request, self.template_name, {'form': form})


class LogoutView(View):
    """
    User logout view
    """
    def get(self, request):
        logout(request)
        messages.success(request, "You have been logged out successfully.")
        return redirect('home')


class DashboardView(LoginRequiredMixin, TemplateView):
    """
    Main dashboard view (role-based)
    """
    login_url = 'login'
    
    def get_template_names(self):
        """Return template based on user role"""
        templates = {
            'student': 'dashboard/student_dashboard.html',
            'teacher': 'dashboard/teacher_dashboard.html',
            'parent': 'dashboard/parent_dashboard.html',
            'admin': 'dashboard/admin_dashboard.html',
        }
        return [templates.get(self.request.user.role, 'dashboard/dashboard.html')]
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Add role-specific context
        if user.role == 'student':
            from apps.admission.models import Admission
            from apps.academics.models import TestResult, Attendance
            
            try:
                admission = Admission.objects.get(student=user)
                context['admission'] = admission
                context['course'] = admission.course
                context['recent_results'] = TestResult.objects.filter(student=user).order_by('-test_date')[:5]
                context['attendance_percentage'] = (
                    Attendance.objects.filter(student=user, status='present').count() / 
                    Attendance.objects.filter(student=user).count() * 100
                    if Attendance.objects.filter(student=user).count() > 0 else 0
                )
            except Admission.DoesNotExist:
                context['admission'] = None
        
        elif user.role == 'teacher':
            from apps.academics.models import Timetable, TestResult
            context['timetables'] = Timetable.objects.filter(faculty__user=user)
            context['pending_results'] = TestResult.objects.filter(student__isnull=True)
        
        elif user.role == 'parent':
            from apps.admission.models import Admission
            context['children'] = Admission.objects.filter(parent=user)
        
        elif user.role == 'admin':
            from apps.admission.models import Admission
            context['pending_admissions'] = Admission.objects.filter(status='pending').count()
            context['total_students'] = User.objects.filter(role='student').count()
            context['total_teachers'] = User.objects.filter(role='teacher').count()
        
        return context


class ProfileView(LoginRequiredMixin, UpdateView):
    """
    User profile update view
    """
    model = User
    form_class = CustomUserChangeForm
    template_name = 'accounts/profile.html'
    success_url = reverse_lazy('profile')
    
    def get_object(self, queryset=None):
        return self.request.user
    
    def form_valid(self, form):
        messages.success(self.request, "Profile updated successfully!")
        return super().form_valid(form)
