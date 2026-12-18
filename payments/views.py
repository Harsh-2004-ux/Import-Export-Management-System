from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from core.mixins import ManagerOrOwnerMixin
from .models import Payment
from .forms import PaymentForm


class PaymentListView(LoginRequiredMixin, ListView):
    model = Payment
    template_name = 'payments/payment_list.html'
    context_object_name = 'payments'
    paginate_by = 25

    def get_queryset(self):
        qs = Payment.objects.select_related('import_order', 'export_order').all()
        status = self.request.GET.get('status')
        direction = self.request.GET.get('direction')
        if status:
            qs = qs.filter(status=status)
        if direction:
            qs = qs.filter(direction=direction)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        base = Payment.objects.all()
        ctx['total_incoming'] = sum(p.amount for p in base.filter(direction='INCOMING', status='PAID'))
        ctx['total_outgoing'] = sum(p.amount for p in base.filter(direction='OUTGOING', status='PAID'))
        ctx['total_pending'] = base.filter(status__in=['PENDING', 'PARTIAL']).count()
        return ctx


class PaymentCreateView(ManagerOrOwnerMixin, CreateView):
    model = Payment
    form_class = PaymentForm
    template_name = 'payments/payment_form.html'
    success_url = reverse_lazy('payments:list')

    def form_valid(self, form):
        form.instance.recorded_by = self.request.user
        messages.success(self.request, "Payment recorded.")
        return super().form_valid(form)


class PaymentUpdateView(ManagerOrOwnerMixin, UpdateView):
    model = Payment
    form_class = PaymentForm
    template_name = 'payments/payment_form.html'
    success_url = reverse_lazy('payments:list')

    def form_valid(self, form):
        messages.success(self.request, "Payment updated.")
        return super().form_valid(form)


class PaymentDeleteView(ManagerOrOwnerMixin, DeleteView):
    model = Payment
    success_url = reverse_lazy('payments:list')
    allowed_roles = ['OWNER']

    def form_valid(self, form):
        messages.success(self.request, "Payment deleted.")
        return super().form_valid(form)
