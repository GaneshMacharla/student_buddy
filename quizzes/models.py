from django.db import models
from django.conf import settings
from django.urls import reverse


class Question(models.Model):
    """Quiz question model"""
    
    class QuestionType(models.TextChoices):
        MCQ = 'mcq', 'Multiple Choice'
        TRUE_FALSE = 'tf', 'True/False'
        SHORT = 'short', 'Short Answer'
    
    class Difficulty(models.TextChoices):
        EASY = 'easy', '🟢 Easy'
        MEDIUM = 'medium', '🟡 Medium'
        HARD = 'hard', '🔴 Hard'
    
    text = models.TextField(help_text="The question text")
    question_type = models.CharField(max_length=10, choices=QuestionType.choices, default=QuestionType.MCQ)
    difficulty = models.CharField(max_length=10, choices=Difficulty.choices, default=Difficulty.MEDIUM)
    
    # Link to learning content
    unit = models.ForeignKey('learning.Unit', on_delete=models.CASCADE, related_name='questions')
    concept = models.ForeignKey('learning.Concept', on_delete=models.SET_NULL, null=True, blank=True, related_name='questions')
    
    # For short answer questions
    correct_answer = models.CharField(max_length=500, blank=True, help_text="For short answer questions")
    
    explanation = models.TextField(blank=True, help_text="Explanation shown after answering")
    points = models.PositiveIntegerField(default=10)
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_questions'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['unit', 'difficulty']
    
    def __str__(self):
        return f"{self.text[:50]}..."


class Choice(models.Model):
    """Choices for MCQ questions"""
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.text[:30]} {'✓' if self.is_correct else ''}"


class Quiz(models.Model):
    """Quiz - collection of questions"""
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    unit = models.ForeignKey('learning.Unit', on_delete=models.CASCADE, related_name='quizzes')
    
    time_limit = models.PositiveIntegerField(default=30, help_text="Time limit in minutes")
    passing_score = models.PositiveIntegerField(default=60, help_text="Passing percentage")
    
    is_active = models.BooleanField(default=True)
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_quizzes'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = 'Quizzes'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('quizzes:quiz_detail', kwargs={'pk': self.pk})
    
    @property
    def question_count(self):
        return self.quiz_questions.count()
    
    @property
    def total_points(self):
        return sum(qq.question.points for qq in self.quiz_questions.all())


class QuizQuestion(models.Model):
    """Link between Quiz and Question with ordering"""
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='quiz_questions')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='in_quizzes')
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order']
        unique_together = ['quiz', 'question']


class QuizAttempt(models.Model):
    """Record of a user's quiz attempt"""
    
    class Status(models.TextChoices):
        IN_PROGRESS = 'in_progress', 'In Progress'
        COMPLETED = 'completed', 'Completed'
        ABANDONED = 'abandoned', 'Abandoned'
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='quiz_attempts'
    )
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.IN_PROGRESS)
    score = models.PositiveIntegerField(default=0)
    total_questions = models.PositiveIntegerField(default=0)
    correct_answers = models.PositiveIntegerField(default=0)
    
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    time_taken = models.PositiveIntegerField(default=0, help_text="Time taken in seconds")
    
    class Meta:
        ordering = ['-started_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.quiz.title}"
    
    @property
    def accuracy(self):
        if self.total_questions == 0:
            return 0
        return int((self.correct_answers / self.total_questions) * 100)
    
    @property
    def passed(self):
        return self.accuracy >= self.quiz.passing_score


class QuestionResponse(models.Model):
    """User's response to a question in a quiz attempt"""
    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name='responses')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    
    # For MCQ
    selected_choice = models.ForeignKey(Choice, on_delete=models.SET_NULL, null=True, blank=True)
    
    # For short answer
    text_response = models.CharField(max_length=500, blank=True)
    
    is_correct = models.BooleanField(default=False)
    points_earned = models.PositiveIntegerField(default=0)
    
    answered_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['attempt', 'question']
