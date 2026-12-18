from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user with a hard role split between Owner / Manager / Employee.
    The Owner account (username='owner@') is created automatically via a
    post_migrate signal (see accounts.apps.ready) so the system is usable
    immediately after `migrate` with zero manual steps."""

    OWNER = 'OWNER'
    MANAGER = 'MANAGER'
    EMPLOYEE = 'EMPLOYEE'
    ROLE_CHOICES = [
        (OWNER, 'Owner'),
        (MANAGER, 'Manager'),
        (EMPLOYEE, 'Employee'),
    ]

    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=EMPLOYEE, db_index=True)
    phone = models.CharField(max_length=20, blank=True)
    photo = models.ImageField(upload_to='avatars/', blank=True, null=True)
    is_active_employee = models.BooleanField(default=True, help_text="Deactivate to block login without deleting history.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def is_owner(self):
        return self.role == self.OWNER

    @property
    def is_manager(self):
        return self.role == self.MANAGER

    @property
    def is_employee_role(self):
        return self.role == self.EMPLOYEE
