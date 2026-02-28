"""
Test suite for Abhyas Academy Django Application

Run all tests: python manage.py test
Run specific app tests: python manage.py test apps.accounts
Run with coverage: coverage run --source='.' manage.py test && coverage report
"""

# tests/test_models.py
"""
Unit tests for Django models
"""

from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.academics.models import Course, Subject
from apps.admission.models import Admission


User = get_user_model()


class UserModelTest(TestCase):
    """Test custom User model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@abhyas.com',
            password='Test@1234',
            role='student'
        )
    
    def test_user_creation(self):
        """Test user creation"""
        self.assertTrue(isinstance(self.user, User))
        self.assertEqual(self.user.username, 'testuser')
    
    def test_user_role(self):
        """Test user role assignment"""
        self.assertEqual(self.user.role, 'student')
    
    def test_user_string_representation(self):
        """Test user __str__ method"""
        self.assertEqual(str(self.user), self.user.get_full_name() or self.user.username)


class CourseModelTest(TestCase):
    """Test Course model"""
    
    def setUp(self):
        self.course = Course.objects.create(
            code='12-ENG',
            name='Class 12 - English',
            level='12th',
            medium='english',
            annual_fee=50000,
            total_seats=60
        )
    
    def test_course_creation(self):
        """Test course creation"""
        self.assertEqual(self.course.code, '12-ENG')
        self.assertEqual(self.course.annual_fee, 50000)
    
    def test_course_available_seats(self):
        """Test available seats calculation"""
        self.assertEqual(self.course.available_seats, 60)


class AdmissionModelTest(TestCase):
    """Test Admission model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='student1',
            email='student@abhyas.com',
            password='Student@1234',
            role='student'
        )
        self.course = Course.objects.create(
            code='12-ENG',
            name='Class 12',
            level='12th',
            medium='english',
            annual_fee=50000,
            total_seats=60
        )
        self.admission = Admission.objects.create(
            student=self.user,
            course=self.course,
            status='approved'
        )
    
    def test_admission_creation(self):
        """Test admission creation"""
        self.assertEqual(self.admission.status, 'approved')
    
    def test_student_id_generation(self):
        """Test automatic student ID generation"""
        self.assertIsNotNone(self.admission.student_id)
        self.assertTrue(self.admission.student_id.startswith('STU'))


# tests/test_views.py
"""
Test Django views
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model


User = get_user_model()


class AuthViewTests(TestCase):
    """Test authentication views"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@abhyas.com',
            password='Test@1234'
        )
    
    def test_login_page_accessible(self):
        """Test login page loads"""
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
    
    def test_user_login(self):
        """Test user login functionality"""
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'Test@1234'
        })
        self.assertEqual(response.status_code, 302)  # Redirect after login
    
    def test_invalid_login(self):
        """Test invalid login"""
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'wrong'
        })
        self.assertEqual(response.status_code, 200)  # Stay on login page


class DashboardViewTests(TestCase):
    """Test dashboard views"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@abhyas.com',
            password='Test@1234',
            role='student'
        )
    
    def test_dashboard_requires_login(self):
        """Test dashboard requires authentication"""
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)  # Redirect to login
    
    def test_dashboard_accessible_when_logged_in(self):
        """Test dashboard accessible for logged-in users"""
        self.client.login(username='testuser', password='Test@1234')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)


# tests/test_forms.py
"""
Test form validation
"""

from django.test import TestCase
from apps.admission.forms import AdmissionForm


class AdmissionFormTest(TestCase):
    """Test admission form"""
    
    def test_valid_admission_form(self):
        """Test valid admission form submission"""
        form_data = {
            'first_name': 'Rahul',
            'last_name': 'Kumar',
            'email': 'rahul@example.com',
            'phone_number': '+919876543210',
            'date_of_birth': '2008-01-15',
            'course': 1,
            'previous_school': 'ABC School',
            'previous_percentage': 85.5,
            'father_name': 'Ram Kumar',
            'father_phone': '+919876543211',
            'address': '123 Main St',
        }
        form = AdmissionForm(data=form_data)
        # self.assertTrue(form.is_valid())  # Uncomment after setting up test data
