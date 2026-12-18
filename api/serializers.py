from rest_framework import serializers

from accounts.models import User
from suppliers.models import Supplier
from customers.models import Customer
from inventory.models import Product
from imports.models import ImportOrder
from exports.models import ExportOrder
from payments.models import Payment
from employees.models import Employee
from approvals.models import InventoryRequest


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'phone', 'role', 'is_active']
        read_only_fields = ['id', 'role']


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = '__all__'


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = '__all__'


class ProductSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.company_name', read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)
    stock_value = serializers.DecimalField(max_digits=16, decimal_places=2, read_only=True)

    class Meta:
        model = Product
        fields = '__all__'
        read_only_fields = ['product_id']


class ImportOrderSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.company_name', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = ImportOrder
        fields = '__all__'
        read_only_fields = ['import_number', 'total_cost', 'created_by']


class ExportOrderSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.company_name', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = ExportOrder
        fields = '__all__'
        read_only_fields = ['export_number', 'total_price', 'created_by']


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ['reference_no', 'recorded_by']


class EmployeeSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = Employee
        fields = '__all__'
        read_only_fields = ['employee_id']

    def get_full_name(self, obj):
        return obj.user.get_full_name()


class InventoryRequestSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    requested_by_name = serializers.CharField(source='requested_by.username', read_only=True)

    class Meta:
        model = InventoryRequest
        fields = '__all__'
        read_only_fields = ['request_number', 'status', 'requested_by', 'reviewed_by', 'reviewed_at']
