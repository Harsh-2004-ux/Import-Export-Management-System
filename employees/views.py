from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView

from core.mixins import ManagerOrOwnerMixin
from .models import Employee
from .forms import EmployeeCreateForm, EmployeeUpdateForm, EmployeeSelfEditForm


class EmployeeListView(ManagerOrOwnerMixin, ListView):
    model = Employee
    template_name = 'employees/employee_list.html'
    context_object_name = 'employees'
    paginate_by = 25

    def get_queryset(self):
        qs = Employee.objects.select_related('user').all()
        department = self.request.GET.get('department')
        q = self.request.GET.get('q')
        if department:
            qs = qs.filter(department=department)
        if q:
            qs = qs.filter(user__username__icontains=q)
        return qs


class EmployeeDetailView(LoginRequiredMixin, DetailView):
    model = Employee
    template_name = 'employees/employee_detail.html'
    context_object_name = 'employee'

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        user = self.request.user
        if user.role == 'EMPLOYEE' and obj.user_id != user.id:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied("You can only view your own profile.")
        return obj


class EmployeeCreateView(ManagerOrOwnerMixin, CreateView):
    model = Employee
    form_class = EmployeeCreateForm
    template_name = 'employees/employee_form.html'
    success_url = reverse_lazy('employees:list')

    @transaction.atomic
    def form_valid(self, form):
        messages.success(self.request, "Employee onboarded successfully. Login credentials created.")
        return super().form_valid(form)


class EmployeeUpdateView(LoginRequiredMixin, UpdateView):
    model = Employee
    template_name = 'employees/employee_form.html'
    success_url = reverse_lazy('employees:list')

    def get_form_class(self):
        return EmployeeUpdateForm if self.request.user.role in ('OWNER', 'MANAGER') else EmployeeSelfEditForm

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        user = self.request.user
        if user.role == 'EMPLOYEE' and obj.user_id != user.id:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied("You can only edit your own profile.")
        return obj

    def form_valid(self, form):
        messages.success(self.request, "Employee profile updated.")
        return super().form_valid(form)

    def get_success_url(self):
        if self.request.user.role == 'EMPLOYEE':
            return reverse_lazy('employees:detail', args=[self.object.pk])
        return str(self.success_url)


class EmployeeDeleteView(ManagerOrOwnerMixin, DeleteView):
    model = Employee
    success_url = reverse_lazy('employees:list')
    allowed_roles = ['OWNER']

    def form_valid(self, form):
        user = self.object.user
        response = super().form_valid(form)
        user.delete()
        messages.success(self.request, "Employee removed.")
        return response
