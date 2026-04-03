from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.academics.models import Subject, Course

User = get_user_model()


class SubjectsAPITest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='admin1',
            email='admin@example.com',
            password='adminpass',
            role='admin'
        )
        self.course = Course.objects.create(code='C1', name='Course1', level='1', medium='english', annual_fee=1000, total_seats=30)
        self.subject = Subject.objects.create(name='Sub1', course=self.course)

    def test_subject_list_requires_auth(self):
        response = self.client.get(reverse('api_subject_list'))
        self.assertEqual(response.status_code, 302)

    def test_subject_list_returns_data(self):
        self.client.login(username='admin1', password='adminpass')
        response = self.client.get(reverse('api_subject_list'))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['name'], 'Sub1')

    def test_course_subjects_endpoint(self):
        self.client.login(username='admin1', password='adminpass')
        url = reverse('api_course_subjects', args=[str(self.course.id)])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['name'], 'Sub1')
