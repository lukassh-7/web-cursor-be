import time
from django.db import transaction
from ninja import Router
from typing import List
from authentication.auth import BearerTokenAuth
from authentication.models import User
from payments.models import CreditTransaction
from .models import SuggestionRequest
from .schemas import (
    SuggestionRequestSchema, SuggestionResponseSchema,
    SuggestionHistorySchema
)

router = Router()
auth = BearerTokenAuth()


@router.post("/suggest", response=SuggestionResponseSchema, auth=auth, tags=["AI Suggestions"])
def get_ai_suggestions(request, data: SuggestionRequestSchema):
    """Get AI suggestions for code (placeholder implementation)"""
    user = request.auth
    
    # Check if user has sufficient credits
    cost_per_suggestion = 1.0  # 1 credit per suggestion
    total_cost = cost_per_suggestion * data.max_suggestions
    
    if user.credit_balance < total_cost:
        return router.api.create_response(
            request,
            {"detail": f"Insufficient credits. Required: {total_cost}, Available: {user.credit_balance}"},
            status=402
        )
    
    # Get user's model preference
    model_to_use = data.model_preference
    if not model_to_use:
        settings = getattr(user, 'settings', None)
        model_to_use = settings.ai_model_preference if settings else 'gpt-3.5'
    
    start_time = time.time()
    
    # Placeholder AI suggestions (in real implementation, this would call actual AI services)
    suggestions = generate_placeholder_suggestions(data.prompt, data.context, data.max_suggestions)
    
    processing_time = int((time.time() - start_time) * 1000)
    tokens_used = len(data.prompt.split()) + sum(len(s.split()) for s in suggestions)
    
    # Deduct credits and create transaction records
    with transaction.atomic():
        # Deduct credits from user
        user.credit_balance -= total_cost
        user.save()
        
        # Create credit transaction
        CreditTransaction.objects.create(
            user=user,
            transaction_type='usage',
            amount=-total_cost,
            description=f"AI suggestions ({model_to_use})"
        )
        
        # Create suggestion request record
        suggestion_request = SuggestionRequest.objects.create(
            user=user,
            prompt=data.prompt,
            context=data.context,
            model_used=model_to_use,
            response="\n".join(suggestions),
            tokens_used=tokens_used,
            cost_credits=total_cost,
            processing_time_ms=processing_time
        )
    
    return {
        "id": suggestion_request.id,
        "suggestions": suggestions,
        "model_used": model_to_use,
        "tokens_used": tokens_used,
        "cost_credits": total_cost,
        "processing_time_ms": processing_time
    }


@router.get("/history", response=List[SuggestionHistorySchema], auth=auth, tags=["AI Suggestions"])
def get_suggestion_history(request):
    """Get user's AI suggestion history"""
    suggestions = SuggestionRequest.objects.filter(user=request.auth)[:50]
    return suggestions


def generate_placeholder_suggestions(prompt: str, context: str, max_suggestions: int) -> List[str]:
    """Generate placeholder AI suggestions (replace with actual AI integration)"""
    base_suggestions = [
        f"// TODO: Implement {prompt.lower()}",
        f"function handle{prompt.title().replace(' ', '')}() {{\n    // Implementation here\n}}",
        f"const {prompt.lower().replace(' ', '_')} = () => {{\n    return null;\n}};",
        f"# {prompt}\ndef process_data():\n    pass",
        f"<!-- {prompt} -->\n<div class=\"container\">\n    <!-- Content here -->\n</div>"
    ]
    
    return base_suggestions[:max_suggestions]
