from django import template

register = template.Library()


@register.filter
def currency(value):
    """Format a number as currency with thousands separators, e.g. 1234567.5 -> 12,34,567.50"""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return value
    return f"{value:,.2f}"


@register.filter
def badge_class(status):
    mapping = {
        'PAID': 'success', 'PENDING': 'warning', 'PARTIAL': 'info',
        'APPROVED': 'success', 'REJECTED': 'danger', 'PENDING_APPROVAL': 'warning',
        'ACTIVE': 'success', 'INACTIVE': 'secondary',
        'IN_TRANSIT': 'info', 'DELIVERED': 'success', 'CANCELLED': 'danger',
    }
    return mapping.get(str(status).upper(), 'secondary')


@register.simple_tag
def query_transform(request, **kwargs):
    updated = request.GET.copy()
    for k, v in kwargs.items():
        updated[k] = v
    return updated.urlencode()
