from django.contrib import admin
from .models import DailyActivity, PerformanceSnapshot


@admin.register(DailyActivity)
class DailyActivityAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'time_spent', 'concepts_completed', 'quizzes_completed', 'consistency_level')
    list_filter = ('date',)
    search_fields = ('user__username',)
    ordering = ('-date',)


@admin.register(PerformanceSnapshot)
class PerformanceSnapshotAdmin(admin.ModelAdmin):
    list_display = ('user', 'subject', 'unit', 'accuracy', 'strength_level', 'updated_at')
    list_filter = ('strength_level', 'subject')
    search_fields = ('user__username', 'subject__name')
