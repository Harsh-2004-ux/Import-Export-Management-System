from django.db import models
from django.urls import reverse
from suppliers.models import Supplier


class Product(models.Model):
    UNIT_CHOICES = [
        ('PCS', 'Pieces'), ('KG', 'Kilogram'), ('TON', 'Ton'), ('LTR', 'Litre'),
        ('BOX', 'Box'), ('CTN', 'Carton'), ('MTR', 'Meter'), ('SET', 'Set'),
    ]
    STATUS_CHOICES = [('ACTIVE', 'Active'), ('INACTIVE', 'Inactive'), ('DISCONTINUED', 'Discontinued')]

    product_id = models.CharField(max_length=30, unique=True, editable=False)
    name = models.CharField(max_length=200, db_index=True)
    category = models.CharField(max_length=100, db_index=True)
    hs_code = models.CharField('HS Code', max_length=20, blank=True)
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, default='PCS')
    purchase_price = models.DecimalField(max_digits=14, decimal_places=2)
    selling_price = models.DecimalField(max_digits=14, decimal_places=2)
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    country = models.CharField(max_length=100, blank=True)
    warehouse = models.CharField(max_length=100, blank=True)
    minimum_stock = models.PositiveIntegerField(default=10)
    current_stock = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='ACTIVE')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        indexes = [models.Index(fields=['category']), models.Index(fields=['current_stock'])]

    def __str__(self):
        return f"{self.name} ({self.product_id})"

    def get_absolute_url(self):
        return reverse('inventory:detail', args=[self.pk])

    def save(self, *args, **kwargs):
        if not self.product_id:
            last = Product.objects.order_by('-id').first()
            next_num = (last.id + 1) if last else 1
            self.product_id = f"PRD-{next_num:05d}"
        super().save(*args, **kwargs)

    @property
    def is_low_stock(self):
        return self.current_stock <= self.minimum_stock

    @property
    def stock_value(self):
        return self.current_stock * self.purchase_price
