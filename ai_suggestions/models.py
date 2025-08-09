from django.db import models
from django.conf import settings
import uuid


class SuggestionRequest(models.Model):
    """Track AI suggestion requests for billing and analytics"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='suggestion_requests')
    prompt = models.TextField()
    context = models.TextField(blank=True)  # Code context
    model_used = models.CharField(max_length=50, default='gpt-3.5')
    response = models.TextField(blank=True)
    tokens_used = models.IntegerField(default=0)
    cost_credits = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    processing_time_ms = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Suggestion {self.id} - {self.user} - {self.model_used}"
