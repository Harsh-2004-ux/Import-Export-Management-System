from django import forms
from .models import ImportOrder


class ImportOrderForm(forms.ModelForm):
    class Meta:
        model = ImportOrder
        fields = ['supplier', 'supplier_owner', 'country', 'invoice_number', 'container_number',
                  'shipping_company', 'product', 'quantity', 'price', 'currency', 'import_date',
                  'arrival_date', 'payment_status', 'remark', 'document_upload', 'invoice_upload']
        widgets = {
            'supplier': forms.Select(attrs={'class': 'form-select'}),
            'supplier_owner': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
            'invoice_number': forms.TextInput(attrs={'class': 'form-control'}),
            'container_number': forms.TextInput(attrs={'class': 'form-control'}),
            'shipping_company': forms.TextInput(attrs={'class': 'form-control'}),
            'product': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'currency': forms.Select(attrs={'class': 'form-select'}),
            'import_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'arrival_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'payment_status': forms.Select(attrs={'class': 'form-select'}),
            'remark': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'document_upload': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'invoice_upload': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }
