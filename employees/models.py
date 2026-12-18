from django.db import models
from django.conf import settings
from django.urls import reverse


class Employee(models.Model):
    GENDER_CHOICES = [('MALE', 'Male'), ('FEMALE', 'Female'), ('OTHER', 'Other')]
    DEPARTMENT_CHOICES = [
        ('IMPORTS', 'Imports'), ('EXPORTS', 'Exports'), ('INVENTORY', 'Inventory / Warehouse'),
        ('ACCOUNTS', 'Accounts & Finance'), ('SALES', 'Sales'), ('ADMIN', 'Administration'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='employee_profile')
    employee_id = models.CharField(max_length=20, unique=True, editable=False)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)
    dob = models.DateField('Date of Birth', null=True, blank=True)
    address = models.TextField(blank=True)
    department = models.CharField(max_length=20, choices=DEPARTMENT_CHOICES, default='ADMIN')
    joining_date = models.DateField(null=True, blank=True)
    salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    emergency_contact_name = models.CharField(max_length=150, blank=True)
    emergency_contact_phone = models.CharField(max_length=30, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['employee_id']

    def __str__(self):
        return f"{self.employee_id} - {self.user.get_full_name() or self.user.username}"

    def get_absolute_url(self):
        return reverse('employees:detail', args=[self.pk])

    def save(self, *args, **kwargs):
        if not self.employee_id:
            last = Employee.objects.order_by('-id').first()
            next_num = (last.id + 1) if last else 1
            self.employee_id = f"EMP-{next_num:04d}"
        super().save(*args, **kwargs)
