from django.db import models
from django.conf import settings
from django.urls import reverse
from suppliers.models import Supplier
from inventory.models import Product


class ImportOrder(models.Model):
    PAYMENT_CHOICES = [('PAID', 'Paid'), ('PENDING', 'Pending'), ('PARTIAL', 'Partial')]
    CURRENCY_CHOICES = [('USD', 'USD'), ('EUR', 'EUR'), ('GBP', 'GBP'), ('INR', 'INR'), ('AED', 'AED'), ('CNY', 'CNY')]

    import_number = models.CharField(max_length=30, unique=True, editable=False)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='import_orders')
    supplier_owner = models.CharField(max_length=150, blank=True)
    country = models.CharField(max_length=100)
    invoice_number = models.CharField(max_length=50, blank=True)
    container_number = models.CharField(max_length=50, blank=True)
    shipping_company = models.CharField(max_length=150, blank=True)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='import_orders')
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=14, decimal_places=2, help_text="Unit price")
    total_cost = models.DecimalField(max_digits=16, decimal_places=2, editable=False, default=0)
    currency = models.CharField(max_length=5, choices=CURRENCY_CHOICES, default='USD')
    import_date = models.DateField()
    arrival_date = models.DateField(null=True, blank=True)
    payment_status = models.CharField(max_length=10, choices=PAYMENT_CHOICES, default='PENDING', db_index=True)
    remark = models.TextField(blank=True)
    document_upload = models.FileField(upload_to='imports/documents/', blank=True, null=True)
    invoice_upload = models.FileField(upload_to='imports/invoices/', blank=True, null=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='import_orders_created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-import_date', '-id']
        indexes = [models.Index(fields=['payment_status']), models.Index(fields=['-import_date'])]

    def __str__(self):
        return self.import_number

    def get_absolute_url(self):
        return reverse('imports:detail', args=[self.pk])

    def save(self, *args, **kwargs):
        self.total_cost = (self.quantity or 0) * (self.price or 0)
        if not self.import_number:
            last = ImportOrder.objects.order_by('-id').first()
            next_num = (last.id + 1) if last else 1
            self.import_number = f"IMP-{next_num:05d}"
        super().save(*args, **kwargs)
