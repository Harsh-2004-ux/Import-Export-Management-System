from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import ListView, CreateView, DetailView

from core.mixins import AnyStaffMixin, ManagerOrOwnerMixin
from core.models import Notification
from .models import InventoryRequest
from .forms import InventoryRequestForm


class InventoryRequestListView(LoginRequiredMixin, ListView):
    model = InventoryRequest
    template_name = 'approvals/request_list.html'
    context_object_name = 'requests'
    paginate_by = 25

    def get_queryset(self):
        qs = InventoryRequest.objects.select_related('product', 'requested_by').all()
        if self.request.user.role == 'EMPLOYEE':
            qs = qs.filter(requested_by=self.request.user)
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        return qs


class InventoryRequestDetailView(LoginRequiredMixin, DetailView):
    model = InventoryRequest
    template_name = 'approvals/request_detail.html'
    context_object_name = 'req'


class InventoryRequestCreateView(AnyStaffMixin, CreateView):
    model = InventoryRequest
    form_class = InventoryRequestForm
    template_name = 'approvals/request_form.html'
    success_url = reverse_lazy('approvals:list')

    def form_valid(self, form):
        form.instance.requested_by = self.request.user
        response = super().form_valid(form)
        Notification.notify_role('MANAGER', f"{self.request.user.username} requested {self.object.get_request_type_display()} of {self.object.quantity} for {self.object.product.name}.", self.object.get_absolute_url())
        messages.success(self.request, "Request submitted for approval.")
        return response


@transaction.atomic
def approve_request(request, pk):
    if request.user.role not in ('OWNER', 'MANAGER'):
        messages.error(request, "You are not permitted to approve requests.")
        return redirect('approvals:list')
    req = get_object_or_404(InventoryRequest, pk=pk)
    if req.status != 'PENDING':
        messages.warning(request, "This request has already been reviewed.")
        return redirect('approvals:detail', pk=pk)

    product = req.product
    if req.request_type == 'ADD':
        product.current_stock += req.quantity
    else:
        if req.quantity > product.current_stock and request.user.role != 'OWNER':
            messages.error(request, "Cannot approve: requested quantity exceeds current stock.")
            return redirect('approvals:detail', pk=pk)
        product.current_stock = max(product.current_stock - req.quantity, 0)
    product.save(update_fields=['current_stock', 'updated_at'])

    req.status = 'APPROVED'
    req.reviewed_by = request.user
    req.reviewed_at = timezone.now()
    req.review_note = request.POST.get('review_note', '')
    req.save()

    Notification.notify(req.requested_by, f"Your request {req.request_number} was approved.", req.get_absolute_url())
    messages.success(request, f"Request {req.request_number} approved and inventory updated.")
    return redirect('approvals:detail', pk=pk)


def reject_request(request, pk):
    if request.user.role not in ('OWNER', 'MANAGER'):
        messages.error(request, "You are not permitted to reject requests.")
        return redirect('approvals:list')
    req = get_object_or_404(InventoryRequest, pk=pk)
    if req.status != 'PENDING':
        messages.warning(request, "This request has already been reviewed.")
        return redirect('approvals:detail', pk=pk)

    req.status = 'REJECTED'
    req.reviewed_by = request.user
    req.reviewed_at = timezone.now()
    req.review_note = request.POST.get('review_note', '')
    req.save()

    Notification.notify(req.requested_by, f"Your request {req.request_number} was rejected.", req.get_absolute_url())
    messages.info(request, f"Request {req.request_number} rejected.")
    return redirect('approvals:detail', pk=pk)
