from django.apps import AppConfig


class PaymentsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'payments'

    def ready(self):
        from core.signals import register_audit_model
        from .models import Payment
        register_audit_model(Payment)
