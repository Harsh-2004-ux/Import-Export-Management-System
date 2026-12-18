from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('reference_no', 'direction', 'amount', 'currency', 'status', 'payment_date')
    list_filter = ('direction', 'status', 'method')
    search_fields = ('reference_no',)
