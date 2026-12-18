from django.contrib import admin
from .models import ExportOrder


@admin.register(ExportOrder)
class ExportOrderAdmin(admin.ModelAdmin):
    list_display = ('export_number', 'customer', 'product', 'quantity', 'total_price', 'payment_status', 'shipment_date')
    list_filter = ('payment_status',)
    search_fields = ('export_number', 'tracking_number')
