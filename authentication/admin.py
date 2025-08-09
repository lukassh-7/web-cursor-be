from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserSettings, UserToken


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin interface for custom User model"""
    list_display = ('email', 'name', 'credit_balance', 'is_freemium', 'is_staff', 'is_active', 'created_at')
    list_filter = ('is_freemium', 'is_staff', 'is_superuser', 'is_active', 'created_at')
    search_fields = ('email', 'name', 'username')
    ordering = ('-created_at',)
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('name', 'username')}),
        ('Credits & Status', {'fields': ('credit_balance', 'is_freemium')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'created_at', 'updated_at')}),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'last_login')
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'name', 'password1', 'password2', 'credit_balance', 'is_freemium'),
        }),
    )


@admin.register(UserSettings)
class UserSettingsAdmin(admin.ModelAdmin):
    """Admin interface for UserSettings"""
    list_display = ('user', 'theme', 'language', 'ai_model_preference', 'notifications_enabled')
    list_filter = ('theme', 'language', 'ai_model_preference', 'notifications_enabled')
    search_fields = ('user__email', 'user__name')
    raw_id_fields = ('user',)


@admin.register(UserToken)
class UserTokenAdmin(admin.ModelAdmin):
    """Admin interface for UserToken"""
    list_display = ('user', 'name', 'is_active', 'created_at', 'last_used_at', 'expires_at')
    list_filter = ('is_active', 'created_at', 'expires_at')
    search_fields = ('user__email', 'user__name', 'name')
    readonly_fields = ('token', 'created_at', 'last_used_at')
    raw_id_fields = ('user',)
