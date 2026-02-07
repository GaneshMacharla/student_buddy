from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, TemplateView

from .models import UserPoints, Badge, UserBadge, Streak


class BadgeListView(LoginRequiredMixin, ListView):
    """View all available badges"""
    model = Badge
    template_name = 'gamification/badge_list.html'
    context_object_name = 'badges'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Get user's earned badges
        earned_ids = UserBadge.objects.filter(user=user).values_list('badge_id', flat=True)
        context['earned_ids'] = list(earned_ids)
        
        return context


class ProfileStatsView(LoginRequiredMixin, TemplateView):
    """User profile with gamification stats"""
    template_name = 'gamification/profile_stats.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Points
        points_obj = UserPoints.objects.filter(user=user).first()
        context['total_points'] = points_obj.total_points if points_obj else 0
        
        # Streak
        streak = Streak.objects.filter(user=user).first()
        context['current_streak'] = streak.current_streak if streak else 0
        context['longest_streak'] = streak.longest_streak if streak else 0
        
        # Badges
        context['earned_badges'] = UserBadge.objects.filter(user=user).select_related('badge')
        context['badge_count'] = context['earned_badges'].count()
        
        # Recent transactions
        from .models import PointTransaction
        context['recent_transactions'] = PointTransaction.objects.filter(user=user)[:10]
        
        return context
