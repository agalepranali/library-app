"""
Admin configuration for Quiz module
"""

from django.contrib import admin
from .models import Quiz, Question, QuestionOption, QuizAttempt, StudentAnswer, QuizLeaderboard


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'quiz_type', 'difficulty_level', 'total_questions', 'is_published', 'attempt_count')
    list_filter = ('quiz_type', 'difficulty_level', 'subject', 'is_published')
    search_fields = ('title', 'subject__name')
    filter_horizontal = ('courses',)
    fieldsets = (
        ('Quiz Information', {'fields': ('title', 'description', 'subject', 'courses', 'quiz_type', 'difficulty_level')}),
        ('Configuration', {'fields': ('total_questions', 'total_marks', 'passing_marks', 'duration_minutes')}),
        ('Options', {'fields': ('show_answers_after_submit', 'allow_review', 'shuffle_questions', 'shuffle_options', 'allow_negative_marking', 'negative_mark_value')}),
        ('Publishing', {'fields': ('is_published', 'publish_date', 'start_date', 'end_date')}),
    )


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('order', 'quiz', 'question_type', 'marks', 'difficulty')
    list_filter = ('quiz', 'question_type', 'difficulty')
    search_fields = ('question_text', 'quiz__title')


@admin.register(QuestionOption)
class QuestionOptionAdmin(admin.ModelAdmin):
    list_display = ('question', 'option_text', 'is_correct', 'order')
    list_filter = ('question__quiz', 'is_correct')
    search_fields = ('option_text', 'question__question_text')


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('student', 'quiz', 'attempt_number', 'score', 'percentage', 'is_passed', 'submission_time')
    list_filter = ('quiz', 'is_passed', 'submission_time')
    search_fields = ('student__username', 'quiz__title')
    readonly_fields = ('submission_time', 'start_time')


@admin.register(StudentAnswer)
class StudentAnswerAdmin(admin.ModelAdmin):
    list_display = ('quiz_attempt', 'question', 'is_correct', 'marks_obtained')
    list_filter = ('quiz_attempt__quiz', 'is_correct')
    search_fields = ('quiz_attempt__student__username',)


@admin.register(QuizLeaderboard)
class QuizLeaderboardAdmin(admin.ModelAdmin):
    list_display = ('student', 'quiz', 'rank', 'score', 'leaderboard_type')
    list_filter = ('leaderboard_type', 'quiz')
    search_fields = ('student__username', 'quiz__title')
    readonly_fields = ('created_at',)
