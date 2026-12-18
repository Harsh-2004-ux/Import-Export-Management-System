from django.apps import AppConfig
from django.db.models.signals import post_migrate


def create_default_owner(sender, **kwargs):
    """Guarantees the hardcoded Owner account exists right after migrate,
    per the spec: username 'owner@' / password 'Owner@123'."""
    from django.conf import settings
    from accounts.models import User
    if not User.objects.filter(username=settings.OWNER_USERNAME).exists():
        User.objects.create_superuser(
            username=settings.OWNER_USERNAME,
            email=settings.OWNER_EMAIL,
            password=settings.OWNER_PASSWORD,
            first_name='System',
            last_name='Owner',
        )
        User.objects.filter(username=settings.OWNER_USERNAME).update(role=User.OWNER)


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'

    def ready(self):
        post_migrate.connect(create_default_owner, sender=self)
