"""
reports.views
-------------
Every report supports three output formats via ?format=csv|excel|pdf
(default html preview page with DataTables). Reports available:
inventory, imports, exports, payments, profit_loss, monthly, yearly.
Only Owner/Manager can access reports & charts (Employees are blocked
per the spec)."""
import csv
from datetime import date

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.http import HttpResponse
from django.views.generic import TemplateView

from core.mixins import ManagerOrOwnerMixin
from inventory.models import Product
from imports.models import ImportOrder
from exports.models import ExportOrder
from payments.models import Payment


def _csv_response(filename, header, rows):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}.csv"'
    writer = csv.writer(response)
    writer.writerow(header)
    writer.writerows(rows)
    return response


def _excel_response(filename, header, rows, title="Report"):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = title[:31]
    ws.append(header)
    for cell in ws[1]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill(start_color='0B3D62', end_color='0B3D62', fill_type='solid')
    for row in rows:
        ws.append(row)
    for i, col in enumerate(header, 1):
        ws.column_dimensions[chr(64 + i) if i <= 26 else 'A'].width = max(14, len(str(col)) + 2)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="{filename}.xlsx"'
    wb.save(response)
    return response


def _pdf_response(filename, header, rows, title="Report"):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import cm
    import io

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), topMargin=1.5 * cm, bottomMargin=1.5 * cm)
    styles = getSampleStyleSheet()
    elements = [Paragraph(f"Import &amp; Export Management System - {title}", styles['Title']),
                Paragraph(f"Generated on {date.today().isoformat()}", styles['Normal']),
                Spacer(1, 12)]

    data = [header] + [[str(c) for c in row] for row in rows]
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0B3D62')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F7FA')]),
    ]))
    elements.append(table)
    doc.build(elements)

    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}.pdf"'
    return response


def _respond(request, filename, header, rows, title):
    fmt = request.GET.get('format', 'html')
    if fmt == 'csv':
        return _csv_response(filename, header, rows)
    if fmt == 'excel':
        return _excel_response(filename, header, rows, title)
    if fmt == 'pdf':
        return _pdf_response(filename, header, rows, title)
    return None


class ReportsHomeView(ManagerOrOwnerMixin, TemplateView):
    template_name = 'reports/reports_home.html'


class InventoryReportView(ManagerOrOwnerMixin, TemplateView):
    template_name = 'reports/inventory_report.html'

    def get(self, request, *args, **kwargs):
        products = Product.objects.select_related('supplier').all()
        header = ['Product ID', 'Name', 'Category', 'Stock', 'Min Stock', 'Unit', 'Purchase Price', 'Selling Price', 'Stock Value', 'Status']
        rows = [[p.product_id, p.name, p.category, p.current_stock, p.minimum_stock, p.get_unit_display(),
                 p.purchase_price, p.selling_price, p.stock_value, p.status] for p in products]
        resp = _respond(request, 'inventory_report', header, rows, 'Inventory Report')
        if resp:
            return resp
        return self.render_to_response({'products': products})


class ImportReportView(ManagerOrOwnerMixin, TemplateView):
    template_name = 'reports/import_report.html'

    def get(self, request, *args, **kwargs):
        orders = ImportOrder.objects.select_related('supplier', 'product').all()
        header = ['Import #', 'Supplier', 'Product', 'Qty', 'Unit Price', 'Total Cost', 'Currency', 'Import Date', 'Payment Status']
        rows = [[o.import_number, o.supplier.company_name, o.product.name, o.quantity, o.price,
                 o.total_cost, o.currency, o.import_date, o.payment_status] for o in orders]
        resp = _respond(request, 'import_report', header, rows, 'Import Report')
        if resp:
            return resp
        return self.render_to_response({'orders': orders})


class ExportReportView(ManagerOrOwnerMixin, TemplateView):
    template_name = 'reports/export_report.html'

    def get(self, request, *args, **kwargs):
        orders = ExportOrder.objects.select_related('customer', 'product').all()
        header = ['Export #', 'Customer', 'Product', 'Qty', 'Unit Price', 'Total Price', 'Shipment Date', 'Payment Status']
        rows = [[o.export_number, o.customer.company_name, o.product.name, o.quantity, o.selling_price,
                 o.total_price, o.shipment_date, o.payment_status] for o in orders]
        resp = _respond(request, 'export_report', header, rows, 'Export Report')
        if resp:
            return resp
        return self.render_to_response({'orders': orders})


class PaymentReportView(ManagerOrOwnerMixin, TemplateView):
    template_name = 'reports/payment_report.html'

    def get(self, request, *args, **kwargs):
        payments = Payment.objects.all()
        header = ['Reference', 'Direction', 'Amount', 'Currency', 'Method', 'Status', 'Date']
        rows = [[p.reference_no, p.get_direction_display(), p.amount, p.currency,
                 p.get_method_display(), p.status, p.payment_date] for p in payments]
        resp = _respond(request, 'payment_report', header, rows, 'Payment Report')
        if resp:
            return resp
        return self.render_to_response({'payments': payments})


class ProfitLossReportView(ManagerOrOwnerMixin, TemplateView):
    template_name = 'reports/profit_loss_report.html'

    def get(self, request, *args, **kwargs):
        rows_data = []
        products = Product.objects.all()
        for p in products:
            imported_qty = ImportOrder.objects.filter(product=p).aggregate(q=Sum('quantity'))['q'] or 0
            exported_qty = ExportOrder.objects.filter(product=p).aggregate(q=Sum('quantity'))['q'] or 0
            revenue = ExportOrder.objects.filter(product=p).aggregate(v=Sum('total_price'))['v'] or 0
            cost = ImportOrder.objects.filter(product=p).aggregate(v=Sum('total_cost'))['v'] or 0
            margin = float(revenue) - float(cost)
            rows_data.append([p.name, imported_qty, exported_qty, cost, revenue, margin])

        header = ['Product', 'Imported Qty', 'Exported Qty', 'Total Cost', 'Total Revenue', 'Profit / Loss']
        resp = _respond(request, 'profit_loss_report', header, rows_data, 'Profit & Loss Report')
        if resp:
            return resp
        return self.render_to_response({'rows': rows_data})


class PeriodReportView(ManagerOrOwnerMixin, TemplateView):
    """Handles both Monthly and Yearly reports via a `period` kwarg."""
    template_name = 'reports/period_report.html'

    def get(self, request, *args, **kwargs):
        period = kwargs.get('period', 'monthly')
        imports = ImportOrder.objects.all()
        exports = ExportOrder.objects.all()

        if period == 'monthly':
            year = request.GET.get('year', date.today().year)
            imports = imports.filter(import_date__year=year)
            exports = exports.filter(shipment_date__year=year)

        rows = []
        if period == 'monthly':
            for m in range(1, 13):
                cost = imports.filter(import_date__month=m).aggregate(v=Sum('total_cost'))['v'] or 0
                revenue = exports.filter(shipment_date__month=m).aggregate(v=Sum('total_price'))['v'] or 0
                rows.append([f"Month {m:02d}", cost, revenue, float(revenue) - float(cost)])
            header = ['Month', 'Total Import Cost', 'Total Export Revenue', 'Profit / Loss']
        else:
            years = sorted(set(list(imports.values_list('import_date__year', flat=True)) +
                                list(exports.values_list('shipment_date__year', flat=True))))
            for y in years:
                cost = imports.filter(import_date__year=y).aggregate(v=Sum('total_cost'))['v'] or 0
                revenue = exports.filter(shipment_date__year=y).aggregate(v=Sum('total_price'))['v'] or 0
                rows.append([y, cost, revenue, float(revenue) - float(cost)])
            header = ['Year', 'Total Import Cost', 'Total Export Revenue', 'Profit / Loss']

        resp = _respond(request, f'{period}_report', header, rows, f'{period.title()} Report')
        if resp:
            return resp
        return self.render_to_response({'rows': rows, 'header': header, 'period': period})
