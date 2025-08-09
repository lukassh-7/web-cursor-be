"""
URL configuration for caretai_backend project.
"""
from django.contrib import admin
from django.urls import path
from ninja import NinjaAPI
from authentication.views import router as auth_router
from payments.views import router as payments_router
from ai_suggestions.views import router as ai_router

# Create the main API instance
api = NinjaAPI(
    title="Caret AI Backend API",
    version="1.0.0",
    description="Backend API for Caret AI Chrome Extension",
    docs_url="/docs/",
)

# Add routers
api.add_router("/auth", auth_router)
api.add_router("/payments", payments_router)
api.add_router("/ai", ai_router)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', api.urls),
]
