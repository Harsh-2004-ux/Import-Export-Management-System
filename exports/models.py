from django.db import models
from django.conf import settings
from django.urls import reverse
from customers.models import Customer
from inventory.models import Product


class ExportOrder(models.Model):
    PAYMENT_CHOICES = [('PAID', 'Paid'), ('PENDING', 'Pending'), ('PARTIAL', 'Partial')]

    export_number = models.CharField(max_length=30, unique=True, editable=False)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='export_orders')
    owner_name = models.CharField(max_length=150, blank=True)
    country = models.CharField(max_length=100)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='export_orders')
    quantity = models.PositiveIntegerField()
    selling_price = models.DecimalField(max_digits=14, decimal_places=2, help_text="Unit price")
    total_price = models.DecimalField(max_digits=16, decimal_places=2, editable=False, default=0)
    shipment_date = models.DateField()
    expected_delivery = models.DateField(null=True, blank=True)
    payment_status = models.CharField(max_length=10, choices=PAYMENT_CHOICES, default='PENDING', db_index=True)
    shipping_company = models.CharField(max_length=150, blank=True)
    tracking_number = models.CharField(max_length=80, blank=True)
    remark = models.TextField(blank=True)
    invoice_upload = models.FileField(upload_to='exports/invoices/', blank=True, null=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='export_orders_created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-shipment_date', '-id']
        indexes = [models.Index(fields=['payment_status']), models.Index(fields=['-shipment_date'])]

    def __str__(self):
        return self.export_number

    def get_absolute_url(self):
        return reverse('exports:detail', args=[self.pk])

    def save(self, *args, **kwargs):
        self.total_price = (self.quantity or 0) * (self.selling_price or 0)
        if not self.export_number:
            last = ExportOrder.objects.order_by('-id').first()
            next_num = (last.id + 1) if last else 1
            self.export_number = f"EXP-{next_num:05d}"
        super().save(*args, **kwargs)
