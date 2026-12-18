from django.apps import AppConfig


class EmployeesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'employees'

    def ready(self):
        from core.signals import register_audit_model
        from .models import Employee
        register_audit_model(Employee)
