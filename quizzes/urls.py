from django.urls import path
from . import views

app_name = 'quizzes'

urlpatterns = [
    path('', views.QuizListView.as_view(), name='quiz_list'),
    path('<int:pk>/', views.QuizDetailView.as_view(), name='quiz_detail'),
    path('<int:pk>/start/', views.start_quiz, name='start_quiz'),
    path('attempt/<int:pk>/', views.take_quiz, name='take_quiz'),
    path('attempt/<int:pk>/submit/', views.submit_quiz, name='submit_quiz'),
    path('attempt/<int:pk>/result/', views.quiz_result, name='quiz_result'),
]
