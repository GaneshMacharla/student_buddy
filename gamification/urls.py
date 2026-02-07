from django.urls import path
from . import views

app_name = 'gamification'

urlpatterns = [
    path('badges/', views.BadgeListView.as_view(), name='badge_list'),
    path('stats/', views.ProfileStatsView.as_view(), name='profile_stats'),
]
