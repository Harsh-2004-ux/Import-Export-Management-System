from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.exceptions import PermissionDenied


class RoleRequiredMixin(UserPassesTestMixin):
    """Restrict a CBV to one or more roles. Usage:
        allowed_roles = ['OWNER', 'MANAGER']
    Owner is always granted access unless explicitly excluded via
    owner_bypass = False, since the Owner has full website access."""
    allowed_roles = []
    owner_bypass = True
    raise_exception = True

    def test_func(self):
        user = self.request.user
        if not user.is_authenticated:
            return False
        if self.owner_bypass and user.role == 'OWNER':
            return True
        return user.role in self.allowed_roles

    def handle_no_permission(self):
        raise PermissionDenied("You do not have permission to access this page.")


class OwnerRequiredMixin(RoleRequiredMixin):
    allowed_roles = ['OWNER']
    owner_bypass = True


class ManagerOrOwnerMixin(RoleRequiredMixin):
    allowed_roles = ['OWNER', 'MANAGER']


class AnyStaffMixin(RoleRequiredMixin):
    allowed_roles = ['OWNER', 'MANAGER', 'EMPLOYEE']
