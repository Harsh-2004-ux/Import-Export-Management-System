from django.db import models
from django.urls import reverse


class Supplier(models.Model):
    STATUS_CHOICES = [('ACTIVE', 'Active'), ('INACTIVE', 'Inactive')]

    company_name = models.CharField(max_length=200, db_index=True)
    owner_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    country = models.CharField(max_length=100, db_index=True)
    address = models.TextField(blank=True)
    gst_vat = models.CharField('GST/VAT Number', max_length=50, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ACTIVE')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['company_name']
        indexes = [models.Index(fields=['company_name', 'country'])]

    def __str__(self):
        return f"{self.company_name} ({self.country})"

    def get_absolute_url(self):
        return reverse('suppliers:detail', args=[self.pk])
