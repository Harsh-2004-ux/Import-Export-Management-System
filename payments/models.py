from django.db import models
from django.conf import settings


class Payment(models.Model):
    """A single payment transaction. Linked optionally to an ImportOrder
    (outgoing / money we pay) or an ExportOrder (incoming / money we receive)."""
    DIRECTION_CHOICES = [('INCOMING', 'Incoming (from customer)'), ('OUTGOING', 'Outgoing (to supplier)')]
    STATUS_CHOICES = [('PAID', 'Paid'), ('PENDING', 'Pending'), ('PARTIAL', 'Partial')]
    METHOD_CHOICES = [
        ('BANK_TRANSFER', 'Bank Transfer'), ('LC', 'Letter of Credit'), ('CASH', 'Cash'),
        ('CHEQUE', 'Cheque'), ('ONLINE', 'Online / Card'),
    ]

    reference_no = models.CharField(max_length=30, unique=True, editable=False)
    direction = models.CharField(max_length=10, choices=DIRECTION_CHOICES, db_index=True)
    import_order = models.ForeignKey('imports.ImportOrder', on_delete=models.CASCADE, null=True, blank=True, related_name='payments')
    export_order = models.ForeignKey('exports.ExportOrder', on_delete=models.CASCADE, null=True, blank=True, related_name='payments')
    amount = models.DecimalField(max_digits=16, decimal_places=2)
    currency = models.CharField(max_length=5, default='USD')
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, default='BANK_TRANSFER')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    payment_date = models.DateField()
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='payments_recorded')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-payment_date', '-id']
        indexes = [models.Index(fields=['status']), models.Index(fields=['direction'])]

    def __str__(self):
        return f"{self.reference_no} - {self.get_direction_display()} - {self.amount}"

    def save(self, *args, **kwargs):
        if not self.reference_no:
            last = Payment.objects.order_by('-id').first()
            next_num = (last.id + 1) if last else 1
            self.reference_no = f"PAY-{next_num:05d}"
        super().save(*args, **kwargs)
