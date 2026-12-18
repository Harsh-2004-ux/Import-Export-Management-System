from django.contrib import admin
from .models import ImportOrder


@admin.register(ImportOrder)
class ImportOrderAdmin(admin.ModelAdmin):
    list_display = ('import_number', 'supplier', 'product', 'quantity', 'total_cost', 'payment_status', 'import_date')
    list_filter = ('payment_status', 'currency')
    search_fields = ('import_number', 'invoice_number', 'container_number')
