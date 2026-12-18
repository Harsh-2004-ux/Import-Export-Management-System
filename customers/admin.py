from django.contrib import admin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'owner_name', 'country', 'phone', 'status')
    list_filter = ('status', 'country')
    search_fields = ('company_name', 'owner_name', 'email')
