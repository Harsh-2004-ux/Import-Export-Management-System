from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

router = DefaultRouter()
router.register('suppliers', views.SupplierViewSet, basename='supplier')
router.register('customers', views.CustomerViewSet, basename='customer')
router.register('products', views.ProductViewSet, basename='product')
router.register('imports', views.ImportOrderViewSet, basename='import-order')
router.register('exports', views.ExportOrderViewSet, basename='export-order')
router.register('payments', views.PaymentViewSet, basename='payment')
router.register('employees', views.EmployeeViewSet, basename='employee')
router.register('approvals', views.InventoryRequestViewSet, basename='approval')

urlpatterns = [
    path('auth/token/', views.IEMSTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/me/', views.MeView.as_view(), name='me'),
    path('', include(router.urls)),
]
