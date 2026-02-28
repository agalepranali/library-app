"""
Views for Quiz module
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.generic import TemplateView, ListView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from django.http import JsonResponse
from .models import Quiz, QuizAttempt, StudentAnswer, QuizLeaderboard, QuestionOption


class QuizListView(ListView):
    """
    List all available quizzes
    """
    model = Quiz
    template_name = 'quiz/quiz_list.html'
    context_object_name = 'quizzes'
    paginate_by = 10
    
    def get_queryset(self):
        return Quiz.objects.filter(is_published=True, start_date__lte=timezone.now()).order_by('-created_at')


class QuizAttemptView(LoginRequiredMixin, TemplateView):
    """
    Quiz attempt view
    """
    login_url = 'login'
    template_name = 'quiz/attempt.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        quiz_id = kwargs.get('quiz_id')
        quiz = get_object_or_404(Quiz, id=quiz_id)
        
        # Check if quiz is available
        if not quiz.is_available():
            context['error'] = "This quiz is not available for attempts"
            return context
        
        # Get or create quiz attempt
        attempt, created = QuizAttempt.objects.get_or_create(
            quiz=quiz,
            student=self.request.user,
            status='in_progress'
        )
        
        context['quiz'] = quiz
        context['attempt'] = attempt
        context['questions'] = quiz.questions.all().order_by('order')
        
        return context
    
    def post(self, request, **kwargs):
        """Submit quiz answers"""
        quiz_id = kwargs.get('quiz_id')
        quiz = get_object_or_404(Quiz, id=quiz_id)
        
        try:
            attempt = QuizAttempt.objects.get(
                quiz=quiz,
                student=request.user,
                status='in_progress'
            )
            
            # Process answers
            for question in quiz.questions.all():
                selected_option_id = request.POST.get(f'question_{question.id}')
                answer_text = request.POST.get(f'answer_text_{question.id}')
                
                selected_option = None
                is_correct = False
                
                if selected_option_id:
                    selected_option = get_object_or_404(QuestionOption, id=selected_option_id)
                    is_correct = selected_option.is_correct
                
                StudentAnswer.objects.update_or_create(
                    quiz_attempt=attempt,
                    question=question,
                    defaults={
                        'selected_option': selected_option,
                        'answer_text': answer_text,
                        'is_correct': is_correct,
                        'marks_obtained': question.marks if is_correct else 0
                    }
                )
            
            # Calculate score
            attempt.calculate_score()
            attempt.status = 'submitted'
            attempt.submission_time = timezone.now()
            attempt.save()
            
            return redirect('quiz_result', attempt_id=attempt.id)
        
        except QuizAttempt.DoesNotExist:
            return redirect('quiz_list')


class QuizResultView(LoginRequiredMixin, TemplateView):
    """
    View quiz results
    """
    login_url = 'login'
    template_name = 'quiz/result.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        attempt_id = kwargs.get('attempt_id')
        attempt = get_object_or_404(QuizAttempt, id=attempt_id, student=self.request.user)
        
        context['attempt'] = attempt
        context['answers'] = attempt.answers.all().select_related('question', 'selected_option')
        
        return context


class LeaderboardView(ListView):
    """
    Quiz leaderboard view
    """
    model = QuizLeaderboard
    template_name = 'quiz/leaderboard.html'
    context_object_name = 'leaderboard'
    paginate_by = 50
    
    def get_queryset(self):
        quiz_id = self.kwargs.get('quiz_id')
        leaderboard_type = self.request.GET.get('type', 'weekly')
        return QuizLeaderboard.objects.filter(
            quiz_id=quiz_id,
            leaderboard_type=leaderboard_type
        ).order_by('rank')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['quiz'] = get_object_or_404(Quiz, id=self.kwargs.get('quiz_id'))
        return context
