import secrets
from typing import Optional
from django.utils import timezone
from ninja.security import HttpBearer
from .models import User, UserToken


class BearerTokenAuth(HttpBearer):
    """Custom bearer token authentication for Django Ninja"""
    
    def authenticate(self, request, token: str) -> Optional[User]:
        try:
            user_token = UserToken.objects.select_related('user').get(
                token=token,
                is_active=True
            )
            
            # Check if token is expired
            if user_token.expires_at and user_token.expires_at < timezone.now():
                return None
            
            # Update last used timestamp
            user_token.last_used_at = timezone.now()
            user_token.save(update_fields=['last_used_at'])
            
            return user_token.user
            
        except UserToken.DoesNotExist:
            return None


def generate_api_token() -> str:
    """Generate a secure API token"""
    return secrets.token_urlsafe(48)


def create_user_token(user: User, name: str = "API Token", expires_days: Optional[int] = None) -> UserToken:
    """Create a new API token for a user"""
    token = generate_api_token()
    
    expires_at = None
    if expires_days:
        expires_at = timezone.now() + timezone.timedelta(days=expires_days)
    
    return UserToken.objects.create(
        user=user,
        token=token,
        name=name,
        expires_at=expires_at
    )
