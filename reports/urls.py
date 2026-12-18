from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.ReportsHomeView.as_view(), name='home'),
    path('inventory/', views.InventoryReportView.as_view(), name='inventory'),
    path('imports/', views.ImportReportView.as_view(), name='imports'),
    path('exports/', views.ExportReportView.as_view(), name='exports'),
    path('payments/', views.PaymentReportView.as_view(), name='payments'),
    path('profit-loss/', views.ProfitLossReportView.as_view(), name='profit_loss'),
    path('monthly/', views.PeriodReportView.as_view(), {'period': 'monthly'}, name='monthly'),
    path('yearly/', views.PeriodReportView.as_view(), {'period': 'yearly'}, name='yearly'),
]
