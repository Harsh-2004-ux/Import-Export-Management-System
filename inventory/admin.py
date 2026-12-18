from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('product_id', 'name', 'category', 'current_stock', 'minimum_stock', 'selling_price', 'status')
    list_filter = ('status', 'category', 'unit')
    search_fields = ('product_id', 'name', 'hs_code')
