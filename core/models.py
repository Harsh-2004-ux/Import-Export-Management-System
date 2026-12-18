from django.db import models
from django.conf import settings


class AuditLog(models.Model):
    """Immutable trail of who did what, when, and from where.
    Populated automatically by signals in core.signals for every
    create / update / delete across the tracked business models,
    plus login/logout events from django.contrib.auth signals."""

    ACTION_LOGIN = 'LOGIN'
    ACTION_LOGOUT = 'LOGOUT'
    ACTION_CREATE = 'CREATE'
    ACTION_UPDATE = 'UPDATE'
    ACTION_DELETE = 'DELETE'
    ACTION_APPROVE = 'APPROVE'
    ACTION_REJECT = 'REJECT'
    ACTION_FAILED_LOGIN = 'FAILED_LOGIN'

    ACTION_CHOICES = [
        (ACTION_LOGIN, 'Login'),
        (ACTION_LOGOUT, 'Logout'),
        (ACTION_CREATE, 'Created'),
        (ACTION_UPDATE, 'Updated'),
        (ACTION_DELETE, 'Deleted'),
        (ACTION_APPROVE, 'Approved'),
        (ACTION_REJECT, 'Rejected'),
        (ACTION_FAILED_LOGIN, 'Failed Login'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='audit_logs'
    )
    username_display = models.CharField(max_length=150, blank=True)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    model_name = models.CharField(max_length=100, blank=True)
    object_id = models.CharField(max_length=50, blank=True)
    object_repr = models.CharField(max_length=255, blank=True)
    description = models.CharField(max_length=500, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [models.Index(fields=['-timestamp']), models.Index(fields=['action'])]

    def __str__(self):
        return f"{self.username_display} - {self.action} - {self.timestamp:%Y-%m-%d %H:%M}"


class Notification(models.Model):
    """In-app notification shown in the top navbar bell dropdown."""
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications'
    )
    verb = models.CharField(max_length=255)
    url = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.recipient}: {self.verb}"

    @staticmethod
    def notify(recipient, verb, url=''):
        return Notification.objects.create(recipient=recipient, verb=verb, url=url)

    @staticmethod
    def notify_role(role, verb, url=''):
        from accounts.models import User
        recipients = User.objects.filter(role=role, is_active=True)
        Notification.objects.bulk_create([
            Notification(recipient=u, verb=verb, url=url) for u in recipients
        ])
