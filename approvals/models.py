from django.db import models
from django.conf import settings
from django.urls import reverse
from inventory.models import Product


class InventoryRequest(models.Model):
    """An Employee cannot add/remove stock directly. Instead they raise a
    request here; a Manager (or the Owner, who can override) approves or
    rejects it. On approval the linked Product's current_stock is updated
    automatically (see approvals.views)."""

    REQUEST_TYPE_CHOICES = [('ADD', 'Add Stock'), ('REMOVE', 'Remove Stock')]
    STATUS_CHOICES = [
        ('PENDING', 'Pending Approval'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected'),
    ]

    request_number = models.CharField(max_length=30, unique=True, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_requests')
    request_type = models.CharField(max_length=10, choices=REQUEST_TYPE_CHOICES)
    quantity = models.PositiveIntegerField()
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='inventory_requests_made')
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='inventory_requests_reviewed')
    review_note = models.CharField(max_length=255, blank=True)
    requested_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-requested_at']
        indexes = [models.Index(fields=['status'])]

    def __str__(self):
        return f"{self.request_number} - {self.get_request_type_display()} {self.quantity} ({self.product.name})"

    def get_absolute_url(self):
        return reverse('approvals:detail', args=[self.pk])

    def save(self, *args, **kwargs):
        if not self.request_number:
            last = InventoryRequest.objects.order_by('-id').first()
            next_num = (last.id + 1) if last else 1
            self.request_number = f"REQ-{next_num:05d}"
        super().save(*args, **kwargs)
