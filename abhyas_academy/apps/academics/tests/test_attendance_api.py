from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.academics.models import Subject, Attendance
from datetime import date

User = get_user_model()


class AttendanceAPITest(TestCase):
    def setUp(self):
        self.client = Client()
        self.student = User.objects.create_user(
            username='studatt',
            email='studatt@example.com',
            password='attpassword',
            role='student'
        )
        self.subject = Subject.objects.create(name='Math')
        # create two attendance records
        Attendance.objects.create(student=self.student, subject=self.subject, date=date.today(), status='present')
        Attendance.objects.create(student=self.student, subject=self.subject, date=date.today(), status='absent')

    def test_student_attendance_summary(self):
        self.client.login(username='studatt', password='attpassword')
        response = self.client.get(reverse('api_attendance_student'))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # should have summary keys and records list
        self.assertIn('percentage', data)
        self.assertIn('records', data)
        self.assertEqual(len(data['records']), 2)
        self.assertEqual(data['total'], 2)
        self.assertEqual(data['present'], 1)

    def test_student_attendance_unauthenticated(self):
        response = self.client.get(reverse('api_attendance_student'))
        self.assertEqual(response.status_code, 302)  # redirected to login
