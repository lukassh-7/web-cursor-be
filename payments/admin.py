from django.contrib import admin
from .models import CreditPackage, PaymentSession, CreditTransaction


@admin.register(CreditPackage)
class CreditPackageAdmin(admin.ModelAdmin):
    """Admin interface for CreditPackage"""
    list_display = ('name', 'credits', 'price_dollars', 'currency', 'is_active', 'created_at')
    list_filter = ('is_active', 'currency', 'created_at')
    search_fields = ('name',)
    ordering = ('price_cents',)


@admin.register(PaymentSession)
class PaymentSessionAdmin(admin.ModelAdmin):
    """Admin interface for PaymentSession"""
    list_display = ('id', 'user', 'credit_package', 'status', 'amount_cents', 'currency', 'created_at')
    list_filter = ('status', 'currency', 'created_at')
    search_fields = ('user__email', 'stripe_session_id')
    readonly_fields = ('stripe_session_id', 'created_at', 'completed_at')
    raw_id_fields = ('user',)


@admin.register(CreditTransaction)
class CreditTransactionAdmin(admin.ModelAdmin):
    """Admin interface for CreditTransaction"""
    list_display = ('user', 'transaction_type', 'amount', 'description', 'created_at')
    list_filter = ('transaction_type', 'created_at')
    search_fields = ('user__email', 'description')
    readonly_fields = ('created_at',)
    raw_id_fields = ('user', 'payment_session')
