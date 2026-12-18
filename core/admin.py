from django.contrib import admin
from .models import AuditLog, Notification


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'username_display', 'action', 'model_name', 'object_repr', 'ip_address')
    list_filter = ('action', 'model_name')
    search_fields = ('username_display', 'object_repr', 'ip_address')
    date_hierarchy = 'timestamp'
    readonly_fields = [f.name for f in AuditLog._meta.fields]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'verb', 'is_read', 'created_at')
    list_filter = ('is_read',)
