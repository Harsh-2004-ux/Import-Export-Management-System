from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView

from core.mixins import AnyStaffMixin, ManagerOrOwnerMixin
from core.models import Notification
from .models import ExportOrder
from .forms import ExportOrderForm


class ExportListView(LoginRequiredMixin, ListView):
    model = ExportOrder
    template_name = 'exports/export_list.html'
    context_object_name = 'exports'
    paginate_by = 25

    def get_queryset(self):
        qs = ExportOrder.objects.select_related('customer', 'product').all()
        q = self.request.GET.get('q')
        status = self.request.GET.get('status')
        country = self.request.GET.get('country')
        date_from = self.request.GET.get('date_from')
        date_to = self.request.GET.get('date_to')
        if q:
            qs = qs.filter(Q(export_number__icontains=q) | Q(tracking_number__icontains=q))
        if status:
            qs = qs.filter(payment_status=status)
        if country:
            qs = qs.filter(country=country)
        if date_from:
            qs = qs.filter(shipment_date__gte=date_from)
        if date_to:
            qs = qs.filter(shipment_date__lte=date_to)
        return qs


class ExportDetailView(LoginRequiredMixin, DetailView):
    model = ExportOrder
    template_name = 'exports/export_detail.html'
    context_object_name = 'order'


class ExportCreateView(AnyStaffMixin, CreateView):
    model = ExportOrder
    form_class = ExportOrderForm
    template_name = 'exports/export_form.html'
    success_url = reverse_lazy('exports:list')

    @transaction.atomic
    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        order = self.object
        product = order.product
        product.current_stock = max(product.current_stock - order.quantity, 0)
        product.save(update_fields=['current_stock', 'updated_at'])
        if self.request.user.role == 'EMPLOYEE':
            Notification.notify_role('MANAGER', f"New export order {order.export_number} needs review.", order.get_absolute_url())
        messages.success(self.request, f"Export {order.export_number} recorded and stock updated.")
        return response


class ExportUpdateView(ManagerOrOwnerMixin, UpdateView):
    model = ExportOrder
    form_class = ExportOrderForm
    template_name = 'exports/export_form.html'
    success_url = reverse_lazy('exports:list')

    def form_valid(self, form):
        messages.success(self.request, "Export order updated.")
        return super().form_valid(form)


class ExportDeleteView(ManagerOrOwnerMixin, DeleteView):
    model = ExportOrder
    success_url = reverse_lazy('exports:list')
    allowed_roles = ['OWNER']

    def form_valid(self, form):
        messages.success(self.request, "Export order deleted.")
        return super().form_valid(form)
