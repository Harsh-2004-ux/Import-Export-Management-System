from django.apps import AppConfig


class SuppliersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'suppliers'

    def ready(self):
        from core.signals import register_audit_model
        from .models import Supplier
        register_audit_model(Supplier)
