from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView

from core.mixins import ManagerOrOwnerMixin
from .models import Supplier
from .forms import SupplierForm


class SupplierListView(LoginRequiredMixin, ListView):
    model = Supplier
    template_name = 'suppliers/supplier_list.html'
    context_object_name = 'suppliers'
    paginate_by = 25

    def get_queryset(self):
        qs = Supplier.objects.all()
        q = self.request.GET.get('q')
        country = self.request.GET.get('country')
        status = self.request.GET.get('status')
        if q:
            qs = qs.filter(company_name__icontains=q)
        if country:
            qs = qs.filter(country=country)
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['countries'] = Supplier.objects.values_list('country', flat=True).distinct().order_by('country')
        return ctx


class SupplierDetailView(LoginRequiredMixin, DetailView):
    model = Supplier
    template_name = 'suppliers/supplier_detail.html'
    context_object_name = 'supplier'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['imports'] = self.object.import_orders.all()[:10]
        return ctx


class SupplierCreateView(ManagerOrOwnerMixin, CreateView):
    model = Supplier
    form_class = SupplierForm
    template_name = 'suppliers/supplier_form.html'
    success_url = reverse_lazy('suppliers:list')

    def form_valid(self, form):
        messages.success(self.request, "Supplier added successfully.")
        return super().form_valid(form)


class SupplierUpdateView(ManagerOrOwnerMixin, UpdateView):
    model = Supplier
    form_class = SupplierForm
    template_name = 'suppliers/supplier_form.html'
    success_url = reverse_lazy('suppliers:list')

    def form_valid(self, form):
        messages.success(self.request, "Supplier updated successfully.")
        return super().form_valid(form)


class SupplierDeleteView(ManagerOrOwnerMixin, DeleteView):
    model = Supplier
    success_url = reverse_lazy('suppliers:list')
    allowed_roles = ['OWNER']  # only Owner can delete, per spec ("Delete Any Record")

    def form_valid(self, form):
        messages.success(self.request, "Supplier deleted.")
        return super().form_valid(form)
