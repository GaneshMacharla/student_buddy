from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Custom admin for User model"""
    list_display = ('username', 'email', 'role', 'is_active', 'date_joined')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    
    fieldsets = UserAdmin.fieldsets + (
        ('Student Buddy', {'fields': ('role', 'avatar', 'bio', 'semester')}),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Student Buddy', {'fields': ('role',)}),
    )
