from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q, F
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView

from core.mixins import ManagerOrOwnerMixin
from .models import Product
from .forms import ProductForm


class ProductListView(LoginRequiredMixin, ListView):
    model = Product
    template_name = 'inventory/product_list.html'
    context_object_name = 'products'
    paginate_by = 25

    def get_queryset(self):
        qs = Product.objects.select_related('supplier').all()
        q = self.request.GET.get('q')
        category = self.request.GET.get('category')
        status = self.request.GET.get('status')
        low_stock = self.request.GET.get('low_stock')
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(product_id__icontains=q) | Q(hs_code__icontains=q))
        if category:
            qs = qs.filter(category=category)
        if status:
            qs = qs.filter(status=status)
        if low_stock:
            qs = qs.filter(current_stock__lte=F('minimum_stock'))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories'] = Product.objects.values_list('category', flat=True).distinct().order_by('category')
        return ctx


class ProductDetailView(LoginRequiredMixin, DetailView):
    model = Product
    template_name = 'inventory/product_detail.html'
    context_object_name = 'product'


class ProductCreateView(ManagerOrOwnerMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'inventory/product_form.html'
    success_url = reverse_lazy('inventory:list')

    def form_valid(self, form):
        messages.success(self.request, "Product added to inventory.")
        return super().form_valid(form)


class ProductUpdateView(ManagerOrOwnerMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'inventory/product_form.html'
    success_url = reverse_lazy('inventory:list')

    def form_valid(self, form):
        messages.success(self.request, "Product updated.")
        return super().form_valid(form)


class ProductDeleteView(ManagerOrOwnerMixin, DeleteView):
    model = Product
    success_url = reverse_lazy('inventory:list')
    allowed_roles = ['OWNER']

    def form_valid(self, form):
        messages.success(self.request, "Product deleted.")
        return super().form_valid(form)
