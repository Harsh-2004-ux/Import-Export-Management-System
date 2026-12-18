from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView

from core.mixins import ManagerOrOwnerMixin
from .models import Customer
from .forms import CustomerForm


class CustomerListView(LoginRequiredMixin, ListView):
    model = Customer
    template_name = 'customers/customer_list.html'
    context_object_name = 'customers'
    paginate_by = 25

    def get_queryset(self):
        qs = Customer.objects.all()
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
        ctx['countries'] = Customer.objects.values_list('country', flat=True).distinct().order_by('country')
        return ctx


class CustomerDetailView(LoginRequiredMixin, DetailView):
    model = Customer
    template_name = 'customers/customer_detail.html'
    context_object_name = 'customer'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['exports'] = self.object.export_orders.all()[:10]
        return ctx


class CustomerCreateView(ManagerOrOwnerMixin, CreateView):
    model = Customer
    form_class = CustomerForm
    template_name = 'customers/customer_form.html'
    success_url = reverse_lazy('customers:list')

    def form_valid(self, form):
        messages.success(self.request, "Customer added successfully.")
        return super().form_valid(form)


class CustomerUpdateView(ManagerOrOwnerMixin, UpdateView):
    model = Customer
    form_class = CustomerForm
    template_name = 'customers/customer_form.html'
    success_url = reverse_lazy('customers:list')

    def form_valid(self, form):
        messages.success(self.request, "Customer updated successfully.")
        return super().form_valid(form)


class CustomerDeleteView(ManagerOrOwnerMixin, DeleteView):
    model = Customer
    success_url = reverse_lazy('customers:list')
    allowed_roles = ['OWNER']

    def form_valid(self, form):
        messages.success(self.request, "Customer deleted.")
        return super().form_valid(form)
