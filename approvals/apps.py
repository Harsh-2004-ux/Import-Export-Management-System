from django.apps import AppConfig


class ApprovalsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'approvals'

    def ready(self):
        from core.signals import register_audit_model
        from .models import InventoryRequest
        register_audit_model(InventoryRequest)
