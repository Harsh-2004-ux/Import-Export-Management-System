import json

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum, Count, F
from django.shortcuts import redirect
from django.utils import timezone
from django.views.generic import TemplateView, View

from inventory.models import Product
from imports.models import ImportOrder
from exports.models import ExportOrder
from payments.models import Payment
from approvals.models import InventoryRequest
from core.models import AuditLog


class DashboardRedirectView(LoginRequiredMixin, View):
    """Single entry point after login; sends each role to its own dashboard."""
    def get(self, request):
        role = request.user.role
        if role == 'OWNER':
            return redirect('dashboard:owner')
        elif role == 'MANAGER':
            return redirect('dashboard:manager')
        return redirect('dashboard:employee')


def _shared_stats():
    today = timezone.now().date()
    month_start = today.replace(day=1)

    total_imports = ImportOrder.objects.aggregate(v=Sum('total_cost'))['v'] or 0
    total_exports = ExportOrder.objects.aggregate(v=Sum('total_price'))['v'] or 0
    inventory_value = sum(p.stock_value for p in Product.objects.all())
    profit = float(total_exports) - float(total_imports)

    pending_payments = Payment.objects.filter(status__in=['PENDING', 'PARTIAL']).aggregate(v=Sum('amount'))['v'] or 0
    paid_payments = Payment.objects.filter(status='PAID').aggregate(v=Sum('amount'))['v'] or 0

    today_orders = ImportOrder.objects.filter(import_date=today).count() + ExportOrder.objects.filter(shipment_date=today).count()
    monthly_orders = ImportOrder.objects.filter(import_date__gte=month_start).count() + ExportOrder.objects.filter(shipment_date__gte=month_start).count()

    low_stock = Product.objects.filter(current_stock__lte=F('minimum_stock'))

    return {
        'total_imports': total_imports,
        'total_exports': total_exports,
        'inventory_value': inventory_value,
        'profit': profit if profit > 0 else 0,
        'loss': abs(profit) if profit < 0 else 0,
        'pending_payments': pending_payments,
        'paid_payments': paid_payments,
        'today_orders': today_orders,
        'monthly_orders': monthly_orders,
        'low_stock_count': low_stock.count(),
        'low_stock_products': low_stock[:8],
    }


def _monthly_series(queryset, date_field, value_field, months=6):
    """Return (labels, values) for the last N months, summing value_field per month."""
    today = timezone.now().date()
    labels, values = [], []
    for i in range(months - 1, -1, -1):
        year = today.year
        month = today.month - i
        while month <= 0:
            month += 12
            year -= 1
        month_qs = queryset.filter(**{f"{date_field}__year": year, f"{date_field}__month": month})
        total = month_qs.aggregate(v=Sum(value_field))['v'] or 0
        labels.append(f"{year}-{month:02d}")
        values.append(float(total))
    return labels, values


class OwnerDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/owner_dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.user.role != 'OWNER':
            return redirect('dashboard:redirect')
        ctx.update(_shared_stats())

        import_labels, import_values = _monthly_series(ImportOrder.objects.all(), 'import_date', 'total_cost')
        export_labels, export_values = _monthly_series(ExportOrder.objects.all(), 'shipment_date', 'total_price')
        ctx['chart_months'] = json.dumps(import_labels)
        ctx['chart_imports'] = json.dumps(import_values)
        ctx['chart_exports'] = json.dumps(export_values)
        ctx['chart_profit'] = json.dumps([round(e - i, 2) for e, i in zip(export_values, import_values)])

        top_products = (ExportOrder.objects.values('product__name')
                        .annotate(qty=Sum('quantity')).order_by('-qty')[:5])
        ctx['top_products_labels'] = json.dumps([p['product__name'] for p in top_products])
        ctx['top_products_values'] = json.dumps([p['qty'] for p in top_products])

        payment_stats = Payment.objects.values('status').annotate(c=Count('id'))
        pm = {row['status']: row['c'] for row in payment_stats}
        ctx['payment_status_labels'] = json.dumps(['Paid', 'Pending', 'Partial'])
        ctx['payment_status_values'] = json.dumps([pm.get('PAID', 0), pm.get('PENDING', 0), pm.get('PARTIAL', 0)])

        ctx['pending_requests_count'] = InventoryRequest.objects.filter(status='PENDING').count()
        ctx['recent_activities'] = AuditLog.objects.all()[:12]
        ctx['recent_imports'] = ImportOrder.objects.select_related('supplier', 'product')[:5]
        ctx['recent_exports'] = ExportOrder.objects.select_related('customer', 'product')[:5]
        return ctx


class ManagerDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/manager_dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.user.role != 'MANAGER':
            return redirect('dashboard:redirect')
        ctx.update(_shared_stats())

        import_labels, import_values = _monthly_series(ImportOrder.objects.all(), 'import_date', 'total_cost')
        export_labels, export_values = _monthly_series(ExportOrder.objects.all(), 'shipment_date', 'total_price')
        ctx['chart_months'] = json.dumps(import_labels)
        ctx['chart_imports'] = json.dumps(import_values)
        ctx['chart_exports'] = json.dumps(export_values)

        ctx['pending_requests'] = InventoryRequest.objects.filter(status='PENDING').select_related('product', 'requested_by')[:8]
        ctx['recent_imports'] = ImportOrder.objects.select_related('supplier', 'product')[:5]
        ctx['recent_exports'] = ExportOrder.objects.select_related('customer', 'product')[:5]
        return ctx


class EmployeeDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/employee_dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.user.role != 'EMPLOYEE':
            return redirect('dashboard:redirect')
        user = self.request.user
        ctx['my_imports'] = ImportOrder.objects.filter(created_by=user).select_related('product')[:8]
        ctx['my_exports'] = ExportOrder.objects.filter(created_by=user).select_related('product')[:8]
        ctx['my_requests'] = InventoryRequest.objects.filter(requested_by=user)[:8]
        ctx['low_stock_products'] = Product.objects.filter(current_stock__lte=F('minimum_stock'))[:8]
        return ctx
