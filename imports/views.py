from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView

from core.mixins import AnyStaffMixin, ManagerOrOwnerMixin
from core.models import Notification
from .models import ImportOrder
from .forms import ImportOrderForm


class ImportListView(LoginRequiredMixin, ListView):
    model = ImportOrder
    template_name = 'imports/import_list.html'
    context_object_name = 'imports'
    paginate_by = 25

    def get_queryset(self):
        qs = ImportOrder.objects.select_related('supplier', 'product').all()
        q = self.request.GET.get('q')
        status = self.request.GET.get('status')
        country = self.request.GET.get('country')
        date_from = self.request.GET.get('date_from')
        date_to = self.request.GET.get('date_to')
        if q:
            qs = qs.filter(Q(import_number__icontains=q) | Q(invoice_number__icontains=q) | Q(container_number__icontains=q))
        if status:
            qs = qs.filter(payment_status=status)
        if country:
            qs = qs.filter(country=country)
        if date_from:
            qs = qs.filter(import_date__gte=date_from)
        if date_to:
            qs = qs.filter(import_date__lte=date_to)
        return qs


class ImportDetailView(LoginRequiredMixin, DetailView):
    model = ImportOrder
    template_name = 'imports/import_detail.html'
    context_object_name = 'order'


class ImportCreateView(AnyStaffMixin, CreateView):
    """Employees, Managers and the Owner can all record an import order,
    but stock is only incremented once payment/goods are confirmed via
    an inventory approval or a manager/owner edit -- to keep employees
    from directly inflating stock, we bump stock here only for
    Manager/Owner submissions; Employee submissions notify the Manager."""
    model = ImportOrder
    form_class = ImportOrderForm
    template_name = 'imports/import_form.html'
    success_url = reverse_lazy('imports:list')

    @transaction.atomic
    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        order = self.object
        if self.request.user.role in ('OWNER', 'MANAGER'):
            product = order.product
            product.current_stock += order.quantity
            product.save(update_fields=['current_stock', 'updated_at'])
            messages.success(self.request, f"Import {order.import_number} recorded and stock updated.")
        else:
            Notification.notify_role('MANAGER', f"New import order {order.import_number} needs review.", order.get_absolute_url())
            messages.success(self.request, f"Import {order.import_number} recorded. A manager will review stock update.")
        return response


class ImportUpdateView(ManagerOrOwnerMixin, UpdateView):
    model = ImportOrder
    form_class = ImportOrderForm
    template_name = 'imports/import_form.html'
    success_url = reverse_lazy('imports:list')

    def form_valid(self, form):
        messages.success(self.request, "Import order updated.")
        return super().form_valid(form)


class ImportDeleteView(ManagerOrOwnerMixin, DeleteView):
    model = ImportOrder
    success_url = reverse_lazy('imports:list')
    allowed_roles = ['OWNER']

    def form_valid(self, form):
        messages.success(self.request, "Import order deleted.")
        return super().form_valid(form)
