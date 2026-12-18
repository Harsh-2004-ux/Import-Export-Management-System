from django import forms
from .models import ExportOrder


class ExportOrderForm(forms.ModelForm):
    class Meta:
        model = ExportOrder
        fields = ['customer', 'owner_name', 'country', 'product', 'quantity', 'selling_price',
                  'shipment_date', 'expected_delivery', 'payment_status', 'shipping_company',
                  'tracking_number', 'remark', 'invoice_upload']
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-select'}),
            'owner_name': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
            'product': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'selling_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'shipment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'expected_delivery': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'payment_status': forms.Select(attrs={'class': 'form-select'}),
            'shipping_company': forms.TextInput(attrs={'class': 'form-control'}),
            'tracking_number': forms.TextInput(attrs={'class': 'form-control'}),
            'remark': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'invoice_upload': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def clean_quantity(self):
        quantity = self.cleaned_data['quantity']
        product = self.cleaned_data.get('product') or (self.instance.product if self.instance.pk else None)
        if product:
            available = product.current_stock + (self.instance.quantity if self.instance.pk and self.instance.product_id == product.id else 0)
            if quantity > available:
                raise forms.ValidationError(f"Only {available} {product.get_unit_display()} available in stock for {product.name}.")
        return quantity
