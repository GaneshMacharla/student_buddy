from django.contrib import admin
from .models import UserPoints, PointTransaction, Badge, UserBadge, Streak


@admin.register(UserPoints)
class UserPointsAdmin(admin.ModelAdmin):
    list_display = ('user', 'total_points', 'updated_at')
    search_fields = ('user__username',)
    ordering = ('-total_points',)


@admin.register(PointTransaction)
class PointTransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'points', 'reason', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'reason')
    ordering = ('-created_at',)


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ('name', 'badge_type', 'icon', 'points_required')
    list_filter = ('badge_type',)
    search_fields = ('name',)


@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ('user', 'badge', 'earned_at')
    list_filter = ('badge', 'earned_at')
    search_fields = ('user__username', 'badge__name')


@admin.register(Streak)
class StreakAdmin(admin.ModelAdmin):
    list_display = ('user', 'current_streak', 'longest_streak', 'last_activity')
    search_fields = ('user__username',)
    ordering = ('-current_streak',)
