from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView
from django.utils import timezone
from django.http import JsonResponse
from django.db.models import Avg, Count

from .models import Quiz, Question, QuizAttempt, QuestionResponse, Choice
from gamification.models import UserPoints, PointTransaction, Streak


class QuizListView(LoginRequiredMixin, ListView):
    """List all available quizzes"""
    model = Quiz
    template_name = 'quizzes/quiz_list.html'
    context_object_name = 'quizzes'
    
    def get_queryset(self):
        return Quiz.objects.filter(is_active=True).select_related('unit__subject')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Get user's attempts for each quiz
        attempts = QuizAttempt.objects.filter(user=user).values('quiz_id').annotate(
            attempt_count=Count('id'),
            best_score=Avg('score')
        )
        context['user_attempts'] = {a['quiz_id']: a for a in attempts}
        
        return context


class QuizDetailView(LoginRequiredMixin, DetailView):
    """Quiz detail - before starting"""
    model = Quiz
    template_name = 'quizzes/quiz_detail.html'
    context_object_name = 'quiz'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Get user's previous attempts
        context['attempts'] = QuizAttempt.objects.filter(
            user=user, quiz=self.object, status=QuizAttempt.Status.COMPLETED
        ).order_by('-completed_at')[:5]
        
        # Check for in-progress attempt
        context['in_progress'] = QuizAttempt.objects.filter(
            user=user, quiz=self.object, status=QuizAttempt.Status.IN_PROGRESS
        ).first()
        
        return context


@login_required
def start_quiz(request, pk):
    """Start a new quiz attempt"""
    quiz = get_object_or_404(Quiz, pk=pk, is_active=True)
    user = request.user
    
    # Check for existing in-progress attempt
    existing = QuizAttempt.objects.filter(
        user=user, quiz=quiz, status=QuizAttempt.Status.IN_PROGRESS
    ).first()
    
    if existing:
        return redirect('quizzes:take_quiz', pk=existing.pk)
    
    # Create new attempt
    attempt = QuizAttempt.objects.create(
        user=user,
        quiz=quiz,
        total_questions=quiz.question_count
    )
    
    return redirect('quizzes:take_quiz', pk=attempt.pk)


@login_required
def take_quiz(request, pk):
    """Take a quiz - answer questions"""
    attempt = get_object_or_404(QuizAttempt, pk=pk, user=request.user)
    
    if attempt.status != QuizAttempt.Status.IN_PROGRESS:
        return redirect('quizzes:quiz_result', pk=attempt.pk)
    
    quiz = attempt.quiz
    questions = Question.objects.filter(
        in_quizzes__quiz=quiz
    ).prefetch_related('choices').order_by('in_quizzes__order')
    
    # Get already answered questions
    answered_ids = attempt.responses.values_list('question_id', flat=True)
    
    if request.method == 'POST':
        # Process submitted answers
        for question in questions:
            answer_key = f'question_{question.id}'
            
            if answer_key not in request.POST:
                continue
            
            answer = request.POST[answer_key]
            
            # Skip if already answered
            if question.id in answered_ids:
                continue
            
            is_correct = False
            points_earned = 0
            
            if question.question_type == Question.QuestionType.MCQ:
                choice = get_object_or_404(Choice, pk=answer, question=question)
                is_correct = choice.is_correct
                
                QuestionResponse.objects.create(
                    attempt=attempt,
                    question=question,
                    selected_choice=choice,
                    is_correct=is_correct,
                    points_earned=question.points if is_correct else 0
                )
            else:
                is_correct = answer.lower().strip() == question.correct_answer.lower().strip()
                
                QuestionResponse.objects.create(
                    attempt=attempt,
                    question=question,
                    text_response=answer,
                    is_correct=is_correct,
                    points_earned=question.points if is_correct else 0
                )
            
            if is_correct:
                attempt.correct_answers += 1
                attempt.score += question.points
                attempt.save()
        
        # Check if quiz is complete
        if attempt.responses.count() >= questions.count():
            return redirect('quizzes:submit_quiz', pk=attempt.pk)
    
    # Calculate time remaining
    elapsed = (timezone.now() - attempt.started_at).total_seconds()
    time_remaining = max(0, quiz.time_limit * 60 - elapsed)
    
    return render(request, 'quizzes/take_quiz.html', {
        'attempt': attempt,
        'quiz': quiz,
        'questions': questions,
        'answered_ids': list(answered_ids),
        'time_remaining': int(time_remaining),
    })


@login_required
def submit_quiz(request, pk):
    """Submit and finalize quiz"""
    attempt = get_object_or_404(QuizAttempt, pk=pk, user=request.user)
    
    if attempt.status == QuizAttempt.Status.COMPLETED:
        return redirect('quizzes:quiz_result', pk=attempt.pk)
    
    # Finalize attempt
    attempt.status = QuizAttempt.Status.COMPLETED
    attempt.completed_at = timezone.now()
    attempt.time_taken = int((attempt.completed_at - attempt.started_at).total_seconds())
    attempt.save()
    
    # Award points
    user = request.user
    points_obj, _ = UserPoints.objects.get_or_create(user=user)
    bonus = 50 if attempt.passed else 10
    total_points = attempt.score + bonus
    
    points_obj.total_points += total_points
    points_obj.save()
    
    PointTransaction.objects.create(
        user=user,
        points=total_points,
        reason=f"Quiz completed: {attempt.quiz.title} ({attempt.accuracy}%)"
    )
    
    # Update streak
    streak, _ = Streak.objects.get_or_create(user=user)
    streak.update_streak(timezone.now().date())
    
    return redirect('quizzes:quiz_result', pk=attempt.pk)


@login_required
def quiz_result(request, pk):
    """Show quiz results"""
    attempt = get_object_or_404(QuizAttempt, pk=pk, user=request.user)
    
    if attempt.status != QuizAttempt.Status.COMPLETED:
        return redirect('quizzes:take_quiz', pk=attempt.pk)
    
    responses = attempt.responses.select_related('question', 'selected_choice')
    
    return render(request, 'quizzes/quiz_result.html', {
        'attempt': attempt,
        'responses': responses,
    })
