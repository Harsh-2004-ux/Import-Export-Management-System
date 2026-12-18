from django import forms
from accounts.models import User
from .models import Employee


class EmployeeCreateForm(forms.ModelForm):
    """Owner/Manager use this to onboard a brand-new Employee: it creates
    both the login (User, role=EMPLOYEE) and the HR profile in one step."""
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    first_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    phone = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Employee
        fields = ['gender', 'dob', 'address', 'department', 'joining_date', 'salary',
                  'emergency_contact_name', 'emergency_contact_phone']
        widgets = {
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'dob': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'joining_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'salary': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'emergency_contact_name': forms.TextInput(attrs={'class': 'form-control'}),
            'emergency_contact_phone': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def save(self, commit=True):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data.get('last_name', ''),
            email=self.cleaned_data.get('email', ''),
            phone=self.cleaned_data.get('phone', ''),
            password=self.cleaned_data['password'],
            role=User.EMPLOYEE,
        )
        employee = super().save(commit=False)
        employee.user = user
        if commit:
            employee.save()
        return employee


class EmployeeUpdateForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ['gender', 'dob', 'address', 'department', 'joining_date', 'salary',
                  'emergency_contact_name', 'emergency_contact_phone']
        widgets = EmployeeCreateForm.Meta.widgets


class EmployeeSelfEditForm(forms.ModelForm):
    """Employees may only edit their own contact-type details, never salary/department."""
    class Meta:
        model = Employee
        fields = ['address', 'emergency_contact_name', 'emergency_contact_phone']
        widgets = {
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'emergency_contact_name': forms.TextInput(attrs={'class': 'form-control'}),
            'emergency_contact_phone': forms.TextInput(attrs={'class': 'form-control'}),
        }
