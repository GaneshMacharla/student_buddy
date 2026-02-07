from django.contrib import admin
from .models import Semester, Subject, Unit, Concept, StudyProgress


class SubjectInline(admin.TabularInline):
    model = Subject
    extra = 1
    fields = ('name', 'code', 'credits')


class UnitInline(admin.TabularInline):
    model = Unit
    extra = 1
    fields = ('number', 'name')


class ConceptInline(admin.TabularInline):
    model = Concept
    extra = 1
    fields = ('order', 'name', 'importance', 'estimated_time')


@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ('name', 'year', 'is_active', 'subject_count')
    list_filter = ('year', 'is_active')
    search_fields = ('name',)
    inlines = [SubjectInline]
    
    def subject_count(self, obj):
        return obj.subjects.count()
    subject_count.short_description = 'Subjects'


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'semester', 'credits', 'total_units')
    list_filter = ('semester', 'credits')
    search_fields = ('name', 'code')
    inlines = [UnitInline]


@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ('name', 'number', 'subject', 'total_concepts')
    list_filter = ('subject__semester', 'subject')
    search_fields = ('name',)
    ordering = ('subject', 'number')
    inlines = [ConceptInline]


@admin.register(Concept)
class ConceptAdmin(admin.ModelAdmin):
    list_display = ('name', 'unit', 'importance', 'estimated_time', 'updated_at')
    list_filter = ('importance', 'unit__subject')
    search_fields = ('name', 'summary')
    ordering = ('unit', 'order')
    
    fieldsets = (
        (None, {'fields': ('name', 'unit', 'order', 'importance', 'estimated_time')}),
        ('Content', {'fields': ('summary', 'detailed_notes', 'key_points')}),
        ('Additional', {'fields': ('formulas', 'tips', 'resources'), 'classes': ('collapse',)}),
    )


@admin.register(StudyProgress)
class StudyProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'concept', 'status', 'time_spent', 'last_studied')
    list_filter = ('status', 'concept__unit__subject')
    search_fields = ('user__username', 'concept__name')
