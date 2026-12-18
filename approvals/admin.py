from django.contrib import admin
from .models import InventoryRequest


@admin.register(InventoryRequest)
class InventoryRequestAdmin(admin.ModelAdmin):
    list_display = ('request_number', 'product', 'request_type', 'quantity', 'status', 'requested_by', 'requested_at')
    list_filter = ('status', 'request_type')
    search_fields = ('request_number',)
