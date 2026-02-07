from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from django.db.models import Sum, Count, Avg
from django.utils import timezone
from datetime import timedelta

from .models import DailyActivity, PerformanceSnapshot
from learning.models import Subject, StudyProgress, Concept
from quizzes.models import QuizAttempt
from gamification.models import UserPoints, Streak


class AnalyticsDashboardView(LoginRequiredMixin, TemplateView):
    """Performance analytics dashboard"""
    template_name = 'analytics/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Overall stats
        context['total_points'] = getattr(
            UserPoints.objects.filter(user=user).first(),
            'total_points', 0
        )
        
        # Streak
        streak = Streak.objects.filter(user=user).first()
        context['current_streak'] = streak.current_streak if streak else 0
        context['longest_streak'] = streak.longest_streak if streak else 0
        
        # Quiz stats
        quiz_attempts = QuizAttempt.objects.filter(
            user=user, status=QuizAttempt.Status.COMPLETED
        )
        context['total_quizzes'] = quiz_attempts.count()
        context['avg_accuracy'] = quiz_attempts.aggregate(
            avg=Avg('score')
        )['avg'] or 0
        
        # Study progress
        progress = StudyProgress.objects.filter(user=user)
        context['concepts_completed'] = progress.filter(
            status=StudyProgress.Status.COMPLETED
        ).count()
        context['concepts_in_progress'] = progress.filter(
            status=StudyProgress.Status.IN_PROGRESS
        ).count()
        context['concepts_needs_revision'] = progress.filter(
            status=StudyProgress.Status.NEEDS_REVISION
        ).count()
        
        # Subject-wise performance
        subject_performance = []
        for subject in Subject.objects.all():
            total = Concept.objects.filter(unit__subject=subject).count()
            completed = progress.filter(
                concept__unit__subject=subject,
                status=StudyProgress.Status.COMPLETED
            ).count()
            
            # Quiz accuracy for subject
            subject_attempts = quiz_attempts.filter(quiz__unit__subject=subject)
            accuracy = 0
            if subject_attempts.exists():
                total_correct = subject_attempts.aggregate(sum=Sum('correct_answers'))['sum'] or 0
                total_questions = subject_attempts.aggregate(sum=Sum('total_questions'))['sum'] or 0
                accuracy = int((total_correct / total_questions * 100)) if total_questions > 0 else 0
            
            subject_performance.append({
                'subject': subject,
                'total': total,
                'completed': completed,
                'progress': int((completed / total * 100)) if total > 0 else 0,
                'accuracy': accuracy,
                'strength': 'strong' if accuracy >= 80 else ('medium' if accuracy >= 50 else 'weak')
            })
        
        context['subject_performance'] = subject_performance
        
        # Weekly activity data for chart
        today = timezone.now().date()
        week_start = today - timedelta(days=6)
        
        weekly_data = []
        for i in range(7):
            day = week_start + timedelta(days=i)
            activity = DailyActivity.objects.filter(user=user, date=day).first()
            weekly_data.append({
                'date': day.strftime('%a'),
                'time_spent': activity.time_spent if activity else 0,
                'level': activity.consistency_level if activity else 'none'
            })
        
        context['weekly_data'] = weekly_data
        
        return context


class LeaderboardView(LoginRequiredMixin, TemplateView):
    """Leaderboard showing top performers"""
    template_name = 'analytics/leaderboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Top users by points
        context['top_by_points'] = UserPoints.objects.select_related('user').order_by(
            '-total_points'
        )[:10]
        
        # Top by streak
        context['top_by_streak'] = Streak.objects.select_related('user').order_by(
            '-current_streak'
        )[:10]
        
        # Top by quiz accuracy
        from django.db.models import F
        context['top_by_accuracy'] = QuizAttempt.objects.filter(
            status=QuizAttempt.Status.COMPLETED
        ).values('user__username').annotate(
            total_correct=Sum('correct_answers'),
            total_questions=Sum('total_questions'),
            attempts=Count('id')
        ).filter(attempts__gte=3).order_by('-total_correct')[:10]
        
        # Current user rank
        user = self.request.user
        try:
            user_points = UserPoints.objects.get(user=user).total_points
            context['user_rank'] = UserPoints.objects.filter(
                total_points__gt=user_points
            ).count() + 1
        except UserPoints.DoesNotExist:
            context['user_rank'] = '-'
        
        return context
