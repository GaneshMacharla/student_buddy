"""
URL configuration for student_buddy project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(pattern_name='learning:dashboard'), name='home'),
    path('accounts/', include('accounts.urls')),
    path('dashboard/', include('learning.urls')),
    path('quizzes/', include('quizzes.urls')),
    path('analytics/', include('analytics.urls')),
    path('gamification/', include('gamification.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0] if settings.STATICFILES_DIRS else '')
