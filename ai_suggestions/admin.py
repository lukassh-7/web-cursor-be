from django.contrib import admin
from .models import SuggestionRequest


@admin.register(SuggestionRequest)
class SuggestionRequestAdmin(admin.ModelAdmin):
    """Admin interface for SuggestionRequest"""
    list_display = ('id', 'user', 'model_used', 'tokens_used', 'cost_credits', 'processing_time_ms', 'created_at')
    list_filter = ('model_used', 'created_at')
    search_fields = ('user__email', 'prompt')
    readonly_fields = ('created_at',)
    raw_id_fields = ('user',)
    
    fieldsets = (
        (None, {'fields': ('user', 'model_used')}),
        ('Request Details', {'fields': ('prompt', 'context')}),
        ('Response', {'fields': ('response',)}),
        ('Metrics', {'fields': ('tokens_used', 'cost_credits', 'processing_time_ms')}),
        ('Timestamps', {'fields': ('created_at',)}),
    )
