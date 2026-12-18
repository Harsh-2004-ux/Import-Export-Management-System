"""
core.signals
------------
Generic audit-log wiring. Rather than hand-writing a post_save/post_delete
receiver in every single app, business apps register their models here
via `register_audit_model(Model)` inside their AppConfig.ready(). Login /
logout / failed-login are wired once, globally, from django.contrib.auth.
"""
from django.db.models.signals import post_save, post_delete
from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.dispatch import receiver

from core.middleware import get_current_request, get_client_ip
from core.models import AuditLog

_registered_models = []


def register_audit_model(model_cls):
    if model_cls in _registered_models:
        return
    _registered_models.append(model_cls)
    post_save.connect(_on_save, sender=model_cls, weak=False)
    post_delete.connect(_on_delete, sender=model_cls, weak=False)


def _current_user():
    request = get_current_request()
    user = getattr(request, 'user', None)
    if user is not None and getattr(user, 'is_authenticated', False):
        return user
    return None


def _on_save(sender, instance, created, **kwargs):
    request = get_current_request()
    user = _current_user()
    AuditLog.objects.create(
        user=user,
        username_display=getattr(user, 'username', 'system'),
        action=AuditLog.ACTION_CREATE if created else AuditLog.ACTION_UPDATE,
        model_name=sender.__name__,
        object_id=str(instance.pk),
        object_repr=str(instance)[:255],
        ip_address=get_client_ip(request),
    )


def _on_delete(sender, instance, **kwargs):
    request = get_current_request()
    user = _current_user()
    AuditLog.objects.create(
        user=user,
        username_display=getattr(user, 'username', 'system'),
        action=AuditLog.ACTION_DELETE,
        model_name=sender.__name__,
        object_id=str(instance.pk),
        object_repr=str(instance)[:255],
        ip_address=get_client_ip(request),
    )


@receiver(user_logged_in)
def log_login(sender, request, user, **kwargs):
    AuditLog.objects.create(
        user=user, username_display=user.username, action=AuditLog.ACTION_LOGIN,
        description='User logged in', ip_address=get_client_ip(request),
    )


@receiver(user_logged_out)
def log_logout(sender, request, user, **kwargs):
    if user is None:
        return
    AuditLog.objects.create(
        user=user, username_display=user.username, action=AuditLog.ACTION_LOGOUT,
        description='User logged out', ip_address=get_client_ip(request),
    )


@receiver(user_login_failed)
def log_failed_login(sender, credentials, request=None, **kwargs):
    AuditLog.objects.create(
        user=None, username_display=credentials.get('username', 'unknown'),
        action=AuditLog.ACTION_FAILED_LOGIN, description='Failed login attempt',
        ip_address=get_client_ip(request),
    )
