def role_flags(request):
    """Expose simple booleans to every template so menus/permissions
    can be toggled without repeating `user.role == '...'` everywhere."""
    user = getattr(request, 'user', None)
    if not user or not user.is_authenticated:
        return {}
    return {
        'is_owner': user.role == 'OWNER',
        'is_manager': user.role == 'MANAGER',
        'is_employee': user.role == 'EMPLOYEE',
        'can_manage': user.role in ('OWNER', 'MANAGER'),
    }


def notifications_ctx(request):
    user = getattr(request, 'user', None)
    if not user or not user.is_authenticated:
        return {}
    qs = user.notifications.all()[:8]
    return {
        'nav_notifications': qs,
        'nav_unread_count': user.notifications.filter(is_read=False).count(),
    }
