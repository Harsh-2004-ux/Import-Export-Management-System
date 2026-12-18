from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from accounts.models import User
from suppliers.models import Supplier
from customers.models import Customer
from inventory.models import Product
from imports.models import ImportOrder
from exports.models import ExportOrder
from payments.models import Payment
from employees.models import Employee
from approvals.models import InventoryRequest

from .serializers import (
    UserSerializer, SupplierSerializer, CustomerSerializer, ProductSerializer,
    ImportOrderSerializer, ExportOrderSerializer, PaymentSerializer,
    EmployeeSerializer, InventoryRequestSerializer,
)
from .permissions import ReadOnlyOrManagerOwner, IsManagerOrOwner, IsOwner


class IEMSTokenObtainPairView(TokenObtainPairView):
    """POST {"username": "...", "password": "..."} -> {"access", "refresh"}"""
    pass


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [ReadOnlyOrManagerOwner]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['country', 'status']
    search_fields = ['company_name', 'owner_name', 'email']
    ordering_fields = ['company_name', 'created_at']


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [ReadOnlyOrManagerOwner]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['country', 'status']
    search_fields = ['company_name', 'owner_name', 'email']
    ordering_fields = ['company_name', 'created_at']


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related('supplier').all()
    serializer_class = ProductSerializer
    permission_classes = [ReadOnlyOrManagerOwner]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'status', 'country', 'warehouse']
    search_fields = ['name', 'product_id', 'hs_code']
    ordering_fields = ['name', 'current_stock', 'selling_price', 'created_at']


class ImportOrderViewSet(viewsets.ModelViewSet):
    queryset = ImportOrder.objects.select_related('supplier', 'product').all()
    serializer_class = ImportOrderSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['payment_status', 'country', 'currency']
    search_fields = ['import_number', 'invoice_number', 'container_number']
    ordering_fields = ['import_date', 'total_cost', 'created_at']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ExportOrderViewSet(viewsets.ModelViewSet):
    queryset = ExportOrder.objects.select_related('customer', 'product').all()
    serializer_class = ExportOrderSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['payment_status', 'country']
    search_fields = ['export_number', 'tracking_number']
    ordering_fields = ['shipment_date', 'total_price', 'created_at']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [IsManagerOrOwner]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'direction', 'method']
    search_fields = ['reference_no']
    ordering_fields = ['payment_date', 'amount']

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.select_related('user').all()
    serializer_class = EmployeeSerializer
    permission_classes = [IsManagerOrOwner]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['department']
    search_fields = ['employee_id', 'user__username']


class InventoryRequestViewSet(viewsets.ModelViewSet):
    queryset = InventoryRequest.objects.select_related('product', 'requested_by').all()
    serializer_class = InventoryRequestSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'request_type']
    ordering_fields = ['requested_at']

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role == 'EMPLOYEE':
            return qs.filter(requested_by=self.request.user)
        return qs

    def perform_create(self, serializer):
        serializer.save(requested_by=self.request.user)
