import stripe
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from ninja import Router
from typing import List
from authentication.auth import BearerTokenAuth
from .models import CreditPackage, PaymentSession, CreditTransaction
from .schemas import (
    CreditPackageResponseSchema, CreatePaymentSessionSchema,
    PaymentSessionResponseSchema, CreditTransactionResponseSchema
)

router = Router()
auth = BearerTokenAuth()

# Configure Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY


@router.get("/packages", response=List[CreditPackageResponseSchema], tags=["Payments"])
def list_credit_packages(request):
    """List available credit packages"""
    packages = CreditPackage.objects.filter(is_active=True)
    return packages


@router.post("/sessions", response=PaymentSessionResponseSchema, auth=auth, tags=["Payments"])
def create_payment_session(request, data: CreatePaymentSessionSchema):
    """Create a Stripe checkout session for purchasing credits"""
    try:
        credit_package = CreditPackage.objects.get(
            id=data.credit_package_id,
            is_active=True
        )
    except CreditPackage.DoesNotExist:
        return router.api.create_response(
            request,
            {"detail": "Credit package not found"},
            status=404
        )
    
    # Create Stripe checkout session
    try:
        stripe_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': credit_package.currency.lower(),
                    'product_data': {
                        'name': credit_package.name,
                        'description': f"{credit_package.credits} AI suggestion credits"
                    },
                    'unit_amount': credit_package.price_cents,
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=data.success_url,
            cancel_url=data.cancel_url,
            metadata={
                'credit_package_id': str(credit_package.id),
                'user_id': str(request.auth.id),
            }
        )
    except stripe.error.StripeError as e:
        return router.api.create_response(
            request,
            {"detail": f"Stripe error: {str(e)}"},
            status=400
        )
    
    # Create payment session record
    payment_session = PaymentSession.objects.create(
        user=request.auth,
        credit_package=credit_package,
        stripe_session_id=stripe_session.id,
        amount_cents=credit_package.price_cents,
        currency=credit_package.currency
    )
    
    return {
        "session_id": payment_session.id,
        "stripe_session_id": stripe_session.id,
        "checkout_url": stripe_session.url,
        "status": payment_session.status
    }


@router.get("/sessions/{session_id}/status", response=dict, auth=auth, tags=["Payments"])
def get_payment_session_status(request, session_id: str):
    """Get payment session status"""
    try:
        payment_session = PaymentSession.objects.get(
            id=session_id,
            user=request.auth
        )
        
        # Check Stripe session status if still pending
        if payment_session.status == 'pending':
            try:
                stripe_session = stripe.checkout.Session.retrieve(payment_session.stripe_session_id)
                if stripe_session.payment_status == 'paid':
                    # Process the successful payment
                    process_successful_payment(payment_session)
                elif stripe_session.status == 'expired':
                    payment_session.status = 'cancelled'
                    payment_session.save()
            except stripe.error.StripeError:
                pass  # Keep current status if Stripe call fails
        
        return {
            "session_id": payment_session.id,
            "status": payment_session.status,
            "amount_cents": payment_session.amount_cents,
            "currency": payment_session.currency,
            "created_at": payment_session.created_at,
            "completed_at": payment_session.completed_at
        }
        
    except PaymentSession.DoesNotExist:
        return router.api.create_response(
            request,
            {"detail": "Payment session not found"},
            status=404
        )


@router.post("/webhook", tags=["Payments"])
def stripe_webhook(request):
    """Handle Stripe webhook events"""
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        return router.api.create_response(
            request,
            {"detail": "Invalid payload"},
            status=400
        )
    except stripe.error.SignatureVerificationError:
        return router.api.create_response(
            request,
            {"detail": "Invalid signature"},
            status=400
        )
    
    # Handle the event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        
        try:
            payment_session = PaymentSession.objects.get(
                stripe_session_id=session['id']
            )
            process_successful_payment(payment_session)
        except PaymentSession.DoesNotExist:
            # Log error - payment session not found
            pass
    
    return {"status": "success"}


@router.get("/transactions", response=List[CreditTransactionResponseSchema], auth=auth, tags=["Payments"])
def list_credit_transactions(request):
    """List user's credit transactions"""
    transactions = CreditTransaction.objects.filter(user=request.auth)[:50]
    return transactions


def process_successful_payment(payment_session: PaymentSession):
    """Process a successful payment and add credits to user"""
    with transaction.atomic():
        if payment_session.status != 'pending':
            return  # Already processed
        
        # Update payment session
        payment_session.status = 'completed'
        payment_session.completed_at = timezone.now()
        payment_session.save()
        
        # Add credits to user
        user = payment_session.user
        credit_amount = payment_session.credit_package.credits
        user.credit_balance += credit_amount
        user.save()
        
        # Create credit transaction record
        CreditTransaction.objects.create(
            user=user,
            transaction_type='purchase',
            amount=credit_amount,
            description=f"Purchased {payment_session.credit_package.name}",
            payment_session=payment_session
        )
