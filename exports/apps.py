from django.apps import AppConfig


class ExportsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'exports'

    def ready(self):
        from core.signals import register_audit_model
        from .models import ExportOrder
        register_audit_model(ExportOrder)
