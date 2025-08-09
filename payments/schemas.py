from typing import List, Optional
from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime
import uuid


class CreditPackageResponseSchema(BaseModel):
    id: int
    name: str
    credits: int
    price_cents: int
    price_dollars: float
    currency: str
    
    class Config:
        from_attributes = True


class CreatePaymentSessionSchema(BaseModel):
    credit_package_id: int
    success_url: str
    cancel_url: str


class PaymentSessionResponseSchema(BaseModel):
    session_id: uuid.UUID
    stripe_session_id: str
    checkout_url: str
    status: str


class CreditTransactionResponseSchema(BaseModel):
    id: uuid.UUID
    transaction_type: str
    amount: Decimal
    description: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class StripeWebhookSchema(BaseModel):
    event_type: str
    session_id: str
