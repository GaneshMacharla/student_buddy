from django.db import models
from django.conf import settings


class DailyActivity(models.Model):
    """Track daily study activity for consistency tracking"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='daily_activities'
    )
    date = models.DateField()
    
    # Activity metrics
    time_spent = models.PositiveIntegerField(default=0, help_text="Minutes spent studying")
    concepts_completed = models.PositiveIntegerField(default=0)
    quizzes_completed = models.PositiveIntegerField(default=0)
    points_earned = models.PositiveIntegerField(default=0)
    
    class Meta:
        unique_together = ['user', 'date']
        ordering = ['-date']
        verbose_name_plural = 'Daily activities'
    
    def __str__(self):
        return f"{self.user.username} - {self.date}"
    
    @property
    def consistency_level(self):
        """Return consistency level based on time spent"""
        if self.time_spent >= 60:  # 1 hour+
            return 'high'
        elif self.time_spent >= 30:  # 30 mins+
            return 'medium'
        elif self.time_spent > 0:
            return 'low'
        return 'none'


class PerformanceSnapshot(models.Model):
    """Track performance by subject/unit"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='performance_snapshots'
    )
    subject = models.ForeignKey('learning.Subject', on_delete=models.CASCADE)
    unit = models.ForeignKey('learning.Unit', on_delete=models.CASCADE, null=True, blank=True)
    
    # Performance metrics
    total_attempts = models.PositiveIntegerField(default=0)
    correct_answers = models.PositiveIntegerField(default=0)
    total_questions = models.PositiveIntegerField(default=0)
    
    # Calculated fields (updated periodically)
    accuracy = models.FloatField(default=0.0)
    strength_level = models.CharField(max_length=20, default='unknown')
    
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'subject', 'unit']
    
    def __str__(self):
        return f"{self.user.username} - {self.subject.name}"
    
    def calculate_accuracy(self):
        if self.total_questions > 0:
            self.accuracy = (self.correct_answers / self.total_questions) * 100
        else:
            self.accuracy = 0
        return self.accuracy
    
    def determine_strength(self):
        """Determine strength level based on accuracy"""
        self.calculate_accuracy()
        if self.accuracy >= 80:
            self.strength_level = 'strong'
        elif self.accuracy >= 50:
            self.strength_level = 'medium'
        else:
            self.strength_level = 'weak'
        return self.strength_level
    
    def save(self, *args, **kwargs):
        self.determine_strength()
        super().save(*args, **kwargs)
