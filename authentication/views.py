from django.contrib.auth import authenticate
from django.db import transaction
from ninja import Router
from typing import List
from .models import User, UserSettings, UserToken
from .schemas import (
    UserCreateSchema, UserLoginSchema, UserUpdateSchema, UserResponseSchema,
    UserSettingsUpdateSchema, UserSettingsResponseSchema, TokenCreateSchema,
    TokenResponseSchema, AuthResponseSchema, CreditBalanceResponseSchema
)
from .auth import BearerTokenAuth, create_user_token

router = Router()
auth = BearerTokenAuth()


@router.post("/create", response=AuthResponseSchema, tags=["Authentication"])
def create_freemium_user(request, data: UserCreateSchema):
    """Create a freemium user with no registration required"""
    with transaction.atomic():
        # Create user
        user = User.objects.create(
            email=data.email,
            name=data.name,
            is_freemium=True,
            credit_balance=100.00
        )
        
        # Set password if provided
        if data.password:
            user.set_password(data.password)
            user.save()
        
        # Create API token
        user_token = create_user_token(user, "Default API Token")
        
        return {
            "user": user,
            "token": user_token.token,
            "message": "Freemium user created successfully"
        }


@router.post("/register", response=AuthResponseSchema, tags=["Authentication"])
def register_user(request, data: UserCreateSchema):
    """Register a new user with email and password"""
    if not data.email or not data.password:
        return router.api.create_response(
            request,
            {"detail": "Email and password are required"},
            status=400
        )
    
    if User.objects.filter(email=data.email).exists():
        return router.api.create_response(
            request,
            {"detail": "Email already registered"},
            status=400
        )
    
    with transaction.atomic():
        user = User.objects.create_user(
            username=data.email,
            email=data.email,
            name=data.name or "",
            password=data.password,
            is_freemium=False
        )
        
        user_token = create_user_token(user, "Registration Token")
        
        return {
            "user": user,
            "token": user_token.token,
            "message": "User registered successfully"
        }


@router.post("/login", response=AuthResponseSchema, tags=["Authentication"])
def login_user(request, data: UserLoginSchema):
    """Login with email and password"""
    user = authenticate(username=data.email, password=data.password)
    
    if not user:
        return router.api.create_response(
            request,
            {"detail": "Invalid credentials"},
            status=401
        )
    
    user_token = create_user_token(user, "Login Token")
    
    return {
        "user": user,
        "token": user_token.token,
        "message": "Login successful"
    }


@router.get("/me", response=UserResponseSchema, auth=auth, tags=["User"])
def get_current_user(request):
    """Get current user information"""
    return request.auth


@router.put("/me", response=UserResponseSchema, auth=auth, tags=["User"])
def update_current_user(request, data: UserUpdateSchema):
    """Update current user information"""
    user = request.auth
    
    if data.email and data.email != user.email:
        if User.objects.filter(email=data.email).exists():
            return router.api.create_response(
                request,
                {"detail": "Email already in use"},
                status=400
            )
        user.email = data.email
        user.username = data.email
    
    if data.name is not None:
        user.name = data.name
    
    user.save()
    return user


@router.get("/me/credits", response=CreditBalanceResponseSchema, auth=auth, tags=["Credits"])
def get_credit_balance(request):
    """Get current user's credit balance"""
    user = request.auth
    return {
        "credit_balance": user.credit_balance,
        "last_updated": user.updated_at
    }


@router.get("/me/settings", response=UserSettingsResponseSchema, auth=auth, tags=["Settings"])
def get_user_settings(request):
    """Get current user's settings"""
    settings, created = UserSettings.objects.get_or_create(user=request.auth)
    return settings


@router.put("/me/settings", response=UserSettingsResponseSchema, auth=auth, tags=["Settings"])
def update_user_settings(request, data: UserSettingsUpdateSchema):
    """Update current user's settings"""
    settings, created = UserSettings.objects.get_or_create(user=request.auth)
    
    for field, value in data.dict(exclude_unset=True).items():
        setattr(settings, field, value)
    
    settings.save()
    return settings


@router.post("/tokens", response=TokenResponseSchema, auth=auth, tags=["Tokens"])
def create_api_token(request, data: TokenCreateSchema):
    """Create a new API token"""
    token = create_user_token(
        user=request.auth,
        name=data.name,
        expires_days=data.expires_days
    )
    
    return {
        "token": token.token,
        "name": token.name,
        "created_at": token.created_at,
        "expires_at": token.expires_at
    }


@router.get("/tokens", response=List[dict], auth=auth, tags=["Tokens"])
def list_api_tokens(request):
    """List user's API tokens (without token values)"""
    tokens = UserToken.objects.filter(user=request.auth, is_active=True)
    return [
        {
            "id": token.id,
            "name": token.name,
            "created_at": token.created_at,
            "last_used_at": token.last_used_at,
            "expires_at": token.expires_at
        }
        for token in tokens
    ]
