from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime
import uuid


class SuggestionRequestSchema(BaseModel):
    prompt: str
    context: Optional[str] = ""
    model_preference: Optional[str] = None
    max_suggestions: Optional[int] = 5


class SuggestionResponseSchema(BaseModel):
    id: uuid.UUID
    suggestions: List[str]
    model_used: str
    tokens_used: int
    cost_credits: float
    processing_time_ms: int
    
    class Config:
        from_attributes = True


class SuggestionHistorySchema(BaseModel):
    id: uuid.UUID
    prompt: str
    model_used: str
    tokens_used: int
    cost_credits: float
    created_at: datetime
    
    class Config:
        from_attributes = True
