from django.db import models
from django.urls import reverse


class Semester(models.Model):
    """Academic semester - top level of learning hierarchy"""
    
    name = models.CharField(max_length=50)  # e.g., "Semester 4"
    year = models.PositiveIntegerField()    # e.g., 2024
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['year', 'name']
        unique_together = ['name', 'year']
    
    def __str__(self):
        return f"{self.name} ({self.year})"
    
    def get_absolute_url(self):
        return reverse('learning:semester_detail', kwargs={'pk': self.pk})


class Subject(models.Model):
    """Subject within a semester"""
    
    name = models.CharField(max_length=100)  # e.g., "Computer Networks"
    code = models.CharField(max_length=20, blank=True)  # e.g., "CS301"
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name='subjects')
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='subjects/', blank=True, null=True)
    credits = models.PositiveIntegerField(default=3)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
        unique_together = ['name', 'semester']
    
    def __str__(self):
        return f"{self.code} - {self.name}" if self.code else self.name
    
    def get_absolute_url(self):
        return reverse('learning:subject_detail', kwargs={'pk': self.pk})
    
    @property
    def total_units(self):
        return self.units.count()


class Unit(models.Model):
    """Unit within a subject"""
    
    name = models.CharField(max_length=100)  # e.g., "Network Models"
    number = models.PositiveIntegerField()   # Unit number for ordering
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='units')
    description = models.TextField(blank=True)
    learning_objectives = models.TextField(blank=True, help_text="What students will learn")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['number']
        unique_together = ['subject', 'number']
    
    def __str__(self):
        return f"Unit {self.number}: {self.name}"
    
    def get_absolute_url(self):
        return reverse('learning:unit_detail', kwargs={'pk': self.pk})
    
    @property
    def total_concepts(self):
        return self.concepts.count()


class Concept(models.Model):
    """Individual concept within a unit - the actual learning content"""
    
    class Importance(models.TextChoices):
        HIGH = 'high', '🔴 High Priority'
        MEDIUM = 'medium', '🟡 Medium Priority'
        LOW = 'low', '🟢 Low Priority'
    
    name = models.CharField(max_length=150)  # e.g., "OSI Model"
    unit = models.ForeignKey(Unit, on_delete=models.CASCADE, related_name='concepts')
    order = models.PositiveIntegerField(default=0)
    
    # Learning content
    summary = models.TextField(help_text="Brief overview of the concept")
    detailed_notes = models.TextField(blank=True, help_text="Detailed explanation")
    key_points = models.TextField(blank=True, help_text="Bullet points of key takeaways")
    formulas = models.TextField(blank=True, help_text="Important formulas (if any)")
    tips = models.TextField(blank=True, help_text="Exam tips and tricks")
    
    # Metadata
    importance = models.CharField(
        max_length=10,
        choices=Importance.choices,
        default=Importance.MEDIUM,
    )
    estimated_time = models.PositiveIntegerField(default=30, help_text="Estimated study time in minutes")
    resources = models.TextField(blank=True, help_text="Additional resources/links")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['order', 'name']
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('learning:concept_detail', kwargs={'pk': self.pk})


class StudyProgress(models.Model):
    """Track student progress on concepts"""
    
    class Status(models.TextChoices):
        NOT_STARTED = 'not_started', 'Not Started'
        IN_PROGRESS = 'in_progress', 'In Progress'
        COMPLETED = 'completed', 'Completed'
        NEEDS_REVISION = 'needs_revision', 'Needs Revision'
    
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='study_progress')
    concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name='progress')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NOT_STARTED)
    
    last_studied = models.DateTimeField(null=True, blank=True)
    time_spent = models.PositiveIntegerField(default=0, help_text="Total time spent in minutes")
    notes = models.TextField(blank=True, help_text="Personal notes")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'concept']
        verbose_name_plural = 'Study progress'
    
    def __str__(self):
        return f"{self.user.username} - {self.concept.name}"
