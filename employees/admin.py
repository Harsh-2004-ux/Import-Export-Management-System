from django.contrib import admin
from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('employee_id', 'user', 'department', 'joining_date', 'salary')
    list_filter = ('department', 'gender')
    search_fields = ('employee_id', 'user__username')
