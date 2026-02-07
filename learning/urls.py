from django.urls import path
from . import views

app_name = 'learning'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('semester/<int:pk>/', views.SemesterDetailView.as_view(), name='semester_detail'),
    path('subject/<int:pk>/', views.SubjectDetailView.as_view(), name='subject_detail'),
    path('unit/<int:pk>/', views.UnitDetailView.as_view(), name='unit_detail'),
    path('concept/<int:pk>/', views.ConceptDetailView.as_view(), name='concept_detail'),
    path('concept/<int:pk>/complete/', views.mark_concept_complete, name='mark_complete'),
    path('concept/<int:pk>/revision/', views.mark_needs_revision, name='mark_revision'),
]
