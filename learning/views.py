from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from django.db.models import Count, Avg

from .models import Semester, Subject, Unit, Concept, StudyProgress
from gamification.models import UserPoints, PointTransaction


class DashboardView(LoginRequiredMixin, ListView):
    """Main student dashboard"""
    model = Semester
    template_name = 'learning/dashboard.html'
    context_object_name = 'semesters'
    
    def get_queryset(self):
        return Semester.objects.filter(is_active=True).prefetch_related('subjects')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Get user stats
        context['total_concepts'] = Concept.objects.count()
        context['completed_concepts'] = StudyProgress.objects.filter(
            user=user, status=StudyProgress.Status.COMPLETED
        ).count()
        
        # Calculate progress percentage
        if context['total_concepts'] > 0:
            context['progress_percentage'] = int(
                (context['completed_concepts'] / context['total_concepts']) * 100
            )
        else:
            context['progress_percentage'] = 0
        
        # Get points
        try:
            context['user_points'] = UserPoints.objects.get(user=user).total_points
        except UserPoints.DoesNotExist:
            context['user_points'] = 0
        
        # Recent activity
        context['recent_progress'] = StudyProgress.objects.filter(
            user=user
        ).order_by('-updated_at')[:5]
        
        return context


class SemesterDetailView(LoginRequiredMixin, DetailView):
    """View semester details with subjects"""
    model = Semester
    template_name = 'learning/semester_detail.html'
    context_object_name = 'semester'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['subjects'] = self.object.subjects.annotate(
            unit_count=Count('units')
        )
        return context


class SubjectDetailView(LoginRequiredMixin, DetailView):
    """View subject details with units"""
    model = Subject
    template_name = 'learning/subject_detail.html'
    context_object_name = 'subject'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['units'] = self.object.units.annotate(
            concept_count=Count('concepts')
        )
        
        # Calculate user progress for this subject
        user = self.request.user
        total_concepts = Concept.objects.filter(unit__subject=self.object).count()
        completed = StudyProgress.objects.filter(
            user=user,
            concept__unit__subject=self.object,
            status=StudyProgress.Status.COMPLETED
        ).count()
        
        context['subject_progress'] = int((completed / total_concepts * 100)) if total_concepts > 0 else 0
        
        return context


class UnitDetailView(LoginRequiredMixin, DetailView):
    """View unit details with concepts"""
    model = Unit
    template_name = 'learning/unit_detail.html'
    context_object_name = 'unit'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        concepts = self.object.concepts.all()
        
        # Get progress for each concept
        concept_progress = {}
        for progress in StudyProgress.objects.filter(user=user, concept__in=concepts):
            concept_progress[progress.concept_id] = progress
        
        context['concepts_with_progress'] = [
            {
                'concept': concept,
                'progress': concept_progress.get(concept.id)
            }
            for concept in concepts
        ]
        
        return context


class ConceptDetailView(LoginRequiredMixin, DetailView):
    """View concept details - the actual study content"""
    model = Concept
    template_name = 'learning/concept_detail.html'
    context_object_name = 'concept'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Get or create progress
        progress, created = StudyProgress.objects.get_or_create(
            user=user,
            concept=self.object,
            defaults={'status': StudyProgress.Status.IN_PROGRESS}
        )
        
        # Update last studied time
        if not created:
            progress.last_studied = timezone.now()
            progress.save()
        
        context['progress'] = progress
        
        # Get related concepts in same unit
        context['related_concepts'] = Concept.objects.filter(
            unit=self.object.unit
        ).exclude(pk=self.object.pk)[:5]
        
        return context


@login_required
def mark_concept_complete(request, pk):
    """Mark a concept as completed"""
    concept = get_object_or_404(Concept, pk=pk)
    user = request.user
    
    progress, created = StudyProgress.objects.get_or_create(
        user=user,
        concept=concept
    )
    
    progress.status = StudyProgress.Status.COMPLETED
    progress.last_studied = timezone.now()
    progress.save()
    
    # Award points
    points_obj, _ = UserPoints.objects.get_or_create(user=user)
    points_obj.total_points += 10
    points_obj.save()
    
    PointTransaction.objects.create(
        user=user,
        points=10,
        reason=f"Completed concept: {concept.name}"
    )
    
    return redirect('learning:concept_detail', pk=pk)


@login_required
def mark_needs_revision(request, pk):
    """Mark a concept as needing revision"""
    concept = get_object_or_404(Concept, pk=pk)
    user = request.user
    
    progress, created = StudyProgress.objects.get_or_create(
        user=user,
        concept=concept
    )
    
    progress.status = StudyProgress.Status.NEEDS_REVISION
    progress.save()
    
    return redirect('learning:concept_detail', pk=pk)
