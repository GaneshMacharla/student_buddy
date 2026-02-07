from django.db import models
from django.conf import settings


class UserPoints(models.Model):
    """Track total points for each user"""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='points'
    )
    total_points = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = 'User points'
    
    def __str__(self):
        return f"{self.user.username}: {self.total_points} points"


class PointTransaction(models.Model):
    """Log of all point transactions"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='point_transactions'
    )
    points = models.IntegerField()  # Can be negative for deductions
    reason = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        sign = '+' if self.points > 0 else ''
        return f"{self.user.username}: {sign}{self.points} - {self.reason}"


class Badge(models.Model):
    """Badges that users can earn"""
    
    class BadgeType(models.TextChoices):
        BRONZE = 'bronze', '🥉 Bronze'
        SILVER = 'silver', '🥈 Silver'
        GOLD = 'gold', '🥇 Gold'
        PLATINUM = 'platinum', '💎 Platinum'
    
    name = models.CharField(max_length=50)
    description = models.CharField(max_length=255)
    icon = models.CharField(max_length=10, default='🏆')  # Emoji icon
    badge_type = models.CharField(max_length=20, choices=BadgeType.choices, default=BadgeType.BRONZE)
    points_required = models.PositiveIntegerField(default=0)
    
    # Criteria fields
    quizzes_required = models.PositiveIntegerField(default=0)
    concepts_required = models.PositiveIntegerField(default=0)
    streak_required = models.PositiveIntegerField(default=0)
    accuracy_required = models.PositiveIntegerField(default=0)  # Percentage
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.icon} {self.name}"


class UserBadge(models.Model):
    """Badges earned by users"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='badges'
    )
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE, related_name='earned_by')
    earned_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'badge']
        ordering = ['-earned_at']
    
    def __str__(self):
        return f"{self.user.username} earned {self.badge.name}"


class Streak(models.Model):
    """Track user study streaks"""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='streak'
    )
    current_streak = models.PositiveIntegerField(default=0)
    longest_streak = models.PositiveIntegerField(default=0)
    last_activity = models.DateField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.username}: {self.current_streak} day streak"
    
    def update_streak(self, activity_date):
        """Update streak based on activity date"""
        from datetime import timedelta
        
        if self.last_activity is None:
            self.current_streak = 1
        elif activity_date == self.last_activity:
            # Same day, no change
            return
        elif activity_date == self.last_activity + timedelta(days=1):
            # Consecutive day
            self.current_streak += 1
        else:
            # Streak broken
            self.current_streak = 1
        
        self.last_activity = activity_date
        self.longest_streak = max(self.longest_streak, self.current_streak)
        self.save()
