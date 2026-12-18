from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.DashboardRedirectView.as_view(), name='redirect'),
    path('owner/', views.OwnerDashboardView.as_view(), name='owner'),
    path('manager/', views.ManagerDashboardView.as_view(), name='manager'),
    path('employee/', views.EmployeeDashboardView.as_view(), name='employee'),
]
