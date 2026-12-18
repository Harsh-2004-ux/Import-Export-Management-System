from django.apps import AppConfig


class ImportsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'imports'

    def ready(self):
        from core.signals import register_audit_model
        from .models import ImportOrder
        register_audit_model(ImportOrder)
