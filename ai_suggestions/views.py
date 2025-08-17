import time
import requests
import json
from django.db import transaction
from ninja import Router
from typing import List
from authentication.auth import BearerTokenAuth
from authentication.models import User
from payments.models import CreditTransaction
from . import constants
from .models import SuggestionRequest
from .schemas import (
    SuggestionRequestSchema, SuggestionResponseSchema,
    SuggestionHistorySchema
)

router = Router()
auth = BearerTokenAuth()


@router.post("/suggest", response=SuggestionResponseSchema, auth=auth, tags=["AI Suggestions"])
def get_ai_suggestions(request, data: SuggestionRequestSchema):
    """Get AI suggestions for code and save to history"""
    # Track processing time
    start_time = time.time()
    
    # Get AI suggestions
    suggestions = call_gemini_api(data.prompt, data.context or "", data.max_suggestions or 5)
    
    # Calculate processing time
    processing_time_ms = int((time.time() - start_time) * 1000)
    
    # Save request to database for history
    suggestion_request = SuggestionRequest.objects.create(
        user=request.auth,
        prompt=data.prompt,
        context=data.context or "",
        model_used="gemini-2.0-flash",
        response="\n".join(suggestions),
        tokens_used=0,  # TODO: Calculate actual tokens from Gemini response
        cost_credits=0.01,  # TODO: Calculate actual cost based on tokens
        processing_time_ms=processing_time_ms
    )
    
    # Return response matching the schema
    return SuggestionResponseSchema(
        id=suggestion_request.id,
        suggestions=suggestions,
        model_used=suggestion_request.model_used,
        tokens_used=suggestion_request.tokens_used,
        cost_credits=float(suggestion_request.cost_credits),
        processing_time_ms=suggestion_request.processing_time_ms
    )


@router.get("/history", response=List[SuggestionHistorySchema], auth=auth, tags=["AI Suggestions"])
def get_suggestion_history(request):
    """Get user's AI suggestion history"""
    suggestions = SuggestionRequest.objects.filter(user=request.auth)[:50]
    return suggestions


def call_gemini_api(prompt: str, context: str, max_suggestions: int) -> List[str]:
    """Call the Gemini API to get AI suggestions"""
    try:
        # Construct the full prompt with context
        full_prompt = f"Context: {context}\n\nPrompt: {prompt}\n\nPlease provide {max_suggestions} code suggestions."
        
        # Gemini API endpoint
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
        
        # Headers
        headers = {
            'Content-Type': 'application/json',
            'X-goog-api-key': constants.GEMINI_API_KEY
        }
        
        # Request payload
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": full_prompt
                        }
                    ]
                }
            ]
        }
        
        # Make the API call
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        
        # Parse the response
        response_data = response.json()
        
        # Extract the generated text from the response
        if 'candidates' in response_data and len(response_data['candidates']) > 0:
            candidate = response_data['candidates'][0]
            if 'content' in candidate and 'parts' in candidate['content']:
                generated_text = candidate['content']['parts'][0].get('text', '')
                
                # Split the generated text into suggestions (simple split by newlines for now)
                suggestions = [s.strip() for s in generated_text.split('\n') if s.strip()]
                
                # Limit to max_suggestions
                return suggestions[:max_suggestions]
        
        return []
        
    except requests.exceptions.RequestException as e:
        print(f"Error calling Gemini API: {e}")
        return []
    except (KeyError, IndexError, json.JSONDecodeError) as e:
        print(f"Error parsing Gemini API response: {e}")
        return []
    except Exception as e:
        print(f"Unexpected error: {e}")
        return []
