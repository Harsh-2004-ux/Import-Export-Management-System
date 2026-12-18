from django.apps import AppConfig


class InventoryConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'inventory'

    def ready(self):
        from core.signals import register_audit_model
        from .models import Product
        register_audit_model(Product)
