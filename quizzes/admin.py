from django.contrib import admin
from .models import Question, Choice, Quiz, QuizQuestion, QuizAttempt, QuestionResponse


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4
    fields = ('text', 'is_correct')


class QuizQuestionInline(admin.TabularInline):
    model = QuizQuestion
    extra = 1
    fields = ('question', 'order')
    raw_id_fields = ('question',)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text_preview', 'question_type', 'difficulty', 'unit', 'points')
    list_filter = ('question_type', 'difficulty', 'unit__subject')
    search_fields = ('text',)
    inlines = [ChoiceInline]
    
    def text_preview(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    text_preview.short_description = 'Question'


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'unit', 'question_count', 'time_limit', 'is_active')
    list_filter = ('is_active', 'unit__subject')
    search_fields = ('title',)
    inlines = [QuizQuestionInline]


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'quiz', 'status', 'score', 'accuracy', 'completed_at')
    list_filter = ('status', 'quiz')
    search_fields = ('user__username', 'quiz__title')
    readonly_fields = ('started_at', 'completed_at')
