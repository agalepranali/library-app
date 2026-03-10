"""
Models for Quiz and Assessment System
"""

from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid

User = get_user_model()


class Quiz(models.Model):
    """
    Quiz templates and configurations
    """
    
    DIFFICULTY_LEVEL = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]
    
    QUIZ_TYPE = [
        ('practice', 'Practice Quiz'),
        ('graded', 'Graded Quiz'),
        ('assignment', 'Assignment'),
        ('mock_test', 'Mock Test'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True, null=True)
    subject = models.ForeignKey('academics.Subject', on_delete=models.CASCADE, related_name='quizzes')
    courses = models.ManyToManyField('academics.Course')
    
    quiz_type = models.CharField(max_length=20, choices=QUIZ_TYPE, default='practice')
    difficulty_level = models.CharField(max_length=20, choices=DIFFICULTY_LEVEL, default='medium')
    
    # Quiz configuration
    total_questions = models.IntegerField(validators=[MinValueValidator(1)])
    total_marks = models.IntegerField(default=100)
    passing_marks = models.IntegerField(default=40)
    duration_minutes = models.IntegerField(default=60, help_text="Time limit in minutes")
    
    # Options
    show_answers_after_submit = models.BooleanField(default=True)
    allow_review = models.BooleanField(default=True)
    shuffle_questions = models.BooleanField(default=True)
    shuffle_options = models.BooleanField(default=True)
    allow_negative_marking = models.BooleanField(default=False)
    negative_mark_value = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Publishing
    is_published = models.BooleanField(default=False)
    publish_date = models.DateTimeField(blank=True, null=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    
    # Statistics
    attempt_count = models.IntegerField(default=0)
    average_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_quizzes')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'quizzes'
        verbose_name = 'Quiz'
        verbose_name_plural = 'Quizzes'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    def is_available(self):
        """Check if quiz is available for attempts"""
        now = timezone.now()
        return self.is_published and self.start_date <= now <= self.end_date
    
    def get_attempt_count(self):
        """Get total attempts on this quiz"""
        return QuizAttempt.objects.filter(quiz=self).count()


class Question(models.Model):
    """
    Quiz questions with multiple choice options
    """
    
    QUESTION_TYPE = [
        ('mcq', 'Multiple Choice'),
        ('true_false', 'True/False'),
        ('short', 'Short Answer'),
        ('fill_blank', 'Fill in the Blank'),
        ('match', 'Matching'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPE, default='mcq')
    
    question_text = models.TextField()
    question_image = models.ImageField(upload_to='quiz/questions/', blank=True, null=True)
    marks = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    
    order = models.IntegerField(default=0)  # Question order
    difficulty = models.CharField(max_length=20, choices=Quiz.DIFFICULTY_LEVEL, default='medium')
    
    # Explanation
    explanation = models.TextField(blank=True, null=True, help_text="Explanation shown after attempt")
    explanation_image = models.ImageField(upload_to='quiz/explanations/', blank=True, null=True)
    
    # Metadata
    topic = models.CharField(max_length=200, blank=True, null=True)
    keywords = models.CharField(max_length=500, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'questions'
        ordering = ['quiz', 'order']
        unique_together = ['quiz', 'order']
    
    def __str__(self):
        return f"Q{self.order}: {self.question_text[:50]}..."


class QuestionOption(models.Model):
    """
    Options for multiple choice questions
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')
    option_text = models.CharField(max_length=500)
    option_image = models.ImageField(upload_to='quiz/options/', blank=True, null=True)
    is_correct = models.BooleanField(default=False)
    order = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'question_options'
        ordering = ['question', 'order']
        unique_together = ['question', 'order']
    
    def __str__(self):
        return f"{self.question.question_text[:30]}... - {self.option_text}"


class QuizAttempt(models.Model):
    """
    Track student quiz attempts and performance
    """
    
    ATTEMPT_STATUS = [
        ('in_progress', 'In Progress'),
        ('submitted', 'Submitted'),
        ('graded', 'Graded'),
        ('abandoned', 'Abandoned'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quiz_attempts', limit_choices_to={'role': 'student'})
    
    attempt_number = models.IntegerField(default=1)
    start_time = models.DateTimeField(auto_now_add=True)
    submission_time = models.DateTimeField(blank=True, null=True)
    time_spent_seconds = models.IntegerField(default=0)
    
    status = models.CharField(max_length=20, choices=ATTEMPT_STATUS, default='in_progress')
    
    # Performance
    total_questions = models.IntegerField()
    total_attempted = models.IntegerField(default=0)
    total_correct = models.IntegerField(default=0)
    score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Results
    is_passed = models.BooleanField(default=False)
    grade = models.CharField(max_length=5, blank=True, null=True)
    
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    device_info = models.CharField(max_length=300, blank=True, null=True)
    is_cheating_suspected = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'quiz_attempts'
        ordering = ['-created_at']
        unique_together = ['quiz', 'student', 'attempt_number']
    
    def __str__(self):
        return f"{self.student.username} - {self.quiz.title} (Attempt {self.attempt_number})"
    
    def calculate_score(self):
        """Calculate score based on answers"""
        answers = self.answers.all()
        correct_answers = answers.filter(is_correct=True).count()
        
        self.total_attempted = answers.count()
        self.total_correct = correct_answers
        
        # Calculate score with negative marking
        incorrect = self.total_attempted - correct_answers
        negative_marks = 0
        if self.quiz.allow_negative_marking:
            negative_marks = incorrect * self.quiz.negative_mark_value
        
        self.score = (correct_answers * self.quiz.total_marks / self.total_questions) - negative_marks
        self.score = max(0, self.score)  # Don't go below 0
        
        self.percentage = (self.score / self.quiz.total_marks) * 100 if self.quiz.total_marks > 0 else 0
        self.is_passed = self.score >= self.quiz.passing_marks
        
        # Assign grade
        if self.percentage >= 90:
            self.grade = 'A+'
        elif self.percentage >= 80:
            self.grade = 'A'
        elif self.percentage >= 70:
            self.grade = 'B'
        elif self.percentage >= 60:
            self.grade = 'C'
        elif self.percentage >= 50:
            self.grade = 'D'
        else:
            self.grade = 'F'
        
        self.save()


class StudentAnswer(models.Model):
    """
    Track individual student answers to quiz questions
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quiz_attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.ForeignKey(QuestionOption, on_delete=models.SET_NULL, null=True, blank=True)
    answer_text = models.TextField(blank=True, null=True)  # For subjective answers
    
    is_correct = models.BooleanField(default=False)
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    time_spent_seconds = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'student_answers'
        unique_together = ['quiz_attempt', 'question']
    
    def __str__(self):
        return f"{self.quiz_attempt.student.username} - Q{self.question.order}"


class QuizLeaderboard(models.Model):
    """
    Leaderboard for quiz performance
    """
    
    LEADERBOARD_TYPE = [
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('all_time', 'All Time'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='leaderboards')
    student = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'student'})
    rank = models.IntegerField()
    score = models.DecimalField(max_digits=5, decimal_places=2)
    percentage = models.DecimalField(max_digits=5, decimal_places=2)
    attempt_count = models.IntegerField(default=1)
    leaderboard_type = models.CharField(max_length=20, choices=LEADERBOARD_TYPE)
    period_start = models.DateField()
    period_end = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'quiz_leaderboards'
        ordering = ['leaderboard_type', 'rank']
        unique_together = ['quiz', 'student', 'leaderboard_type']
    
    def __str__(self):
        return f"Rank {self.rank} - {self.student.username} ({self.leaderboard_type})"
