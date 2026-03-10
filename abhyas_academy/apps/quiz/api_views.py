"""
API Views for Quiz module
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import Quiz, Question, QuestionOption
from apps.academics.models import Subject, Course

class QuizListAPIView(APIView):
    """
    GET  /api/quiz/ - list all quizzes
    POST /api/quiz/ - create new quiz (Admin only)
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        quizzes = Quiz.objects.all().select_related('subject')
        data = []
        for q in quizzes:
            data.append({
                'id': str(q.id),
                'title': q.title,
                'subject_id': str(q.subject.id),
                'subject_name': q.subject.name,
                'quiz_type': q.quiz_type,
                'difficulty_level': q.difficulty_level,
                'total_questions': q.total_questions,
                'duration_minutes': q.duration_minutes,
                'is_published': q.is_published,
                'start_date': q.start_date,
                'end_date': q.end_date,
            })
        return Response(data)

    def post(self, request):
        if not (request.user.is_staff or getattr(request.user, 'role', '') == 'admin'):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        
        data = request.data
        try:
            subject = get_object_or_404(Subject, id=data.get('subject_id'))
            quiz = Quiz.objects.create(
                title=data.get('title'),
                description=data.get('description', ''),
                subject=subject,
                quiz_type=data.get('quiz_type', 'practice'),
                difficulty_level=data.get('difficulty_level', 'medium'),
                total_questions=data.get('total_questions', 10),
                total_marks=data.get('total_marks', 100),
                passing_marks=data.get('passing_marks', 40),
                duration_minutes=data.get('duration_minutes', 60),
                start_date=data.get('start_date', timezone.now()),
                end_date=data.get('end_date', timezone.now() + timezone.timedelta(days=7)),
                is_published=data.get('is_published', 'false').lower() == 'true',
                created_by=request.user
            )
            
            # Handle courses
            course_ids = data.get('course_ids', [])
            if course_ids:
                courses = Course.objects.filter(id__in=course_ids)
                quiz.courses.set(courses)
                
            return Response({'message': 'Quiz created.', 'id': str(quiz.id)}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class QuizDetailAPIView(APIView):
    """
    GET    /api/quiz/<id>/
    PATCH  /api/quiz/<id>/ - update (Admin only)
    DELETE /api/quiz/<id>/ - delete (Admin only)
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, quiz_id):
        q = get_object_or_404(Quiz, id=quiz_id)
        return Response({
            'id': str(q.id),
            'title': q.title,
            'description': q.description,
            'subject_id': str(q.subject.id),
            'subject_name': q.subject.name,
            'quiz_type': q.quiz_type,
            'difficulty_level': q.difficulty_level,
            'total_questions': q.total_questions,
            'total_marks': q.total_marks,
            'passing_marks': q.passing_marks,
            'duration_minutes': q.duration_minutes,
            'is_published': q.is_published,
            'start_date': q.start_date,
            'end_date': q.end_date,
        })

    def patch(self, request, quiz_id):
        if not (request.user.is_staff or getattr(request.user, 'role', '') == 'admin'):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        
        q = get_object_or_404(Quiz, id=quiz_id)
        data = request.data
        
        fields = [
            'title', 'description', 'quiz_type', 'difficulty_level', 
            'total_questions', 'total_marks', 'passing_marks', 
            'duration_minutes', 'is_published', 'start_date', 'end_date'
        ]
        
        for f in fields:
            if f in data:
                val = data[f]
                if f == 'is_published': val = val.lower() == 'true' if isinstance(val, str) else bool(val)
                setattr(q, f, val)
        
        if 'subject_id' in data:
            q.subject = get_object_or_404(Subject, id=data['subject_id'])
            
        if 'course_ids' in data:
            courses = Course.objects.filter(id__in=data['course_ids'])
            q.courses.set(courses)
            
        q.save()
        return Response({'message': 'Quiz updated.'})

    def delete(self, request, quiz_id):
        if not (request.user.is_staff or getattr(request.user, 'role', '') == 'admin'):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        
        q = get_object_or_404(Quiz, id=quiz_id)
        q.delete()
        return Response({'message': 'Quiz deleted.'})
