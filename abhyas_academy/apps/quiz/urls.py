"""
URL Configuration for Quiz module
"""

from django.urls import path
from . import views

urlpatterns = [
    path('', views.QuizListView.as_view(), name='quiz_list'),
    path('<uuid:quiz_id>/attempt/', views.QuizAttemptView.as_view(), name='quiz_attempt'),
    path('attempt/<uuid:attempt_id>/result/', views.QuizResultView.as_view(), name='quiz_result'),
    path('<uuid:quiz_id>/leaderboard/', views.LeaderboardView.as_view(), name='quiz_leaderboard'),
]
