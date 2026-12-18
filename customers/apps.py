from django.apps import AppConfig


class CustomersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'customers'

    def ready(self):
        from core.signals import register_audit_model
        from .models import Customer
        register_audit_model(Customer)
