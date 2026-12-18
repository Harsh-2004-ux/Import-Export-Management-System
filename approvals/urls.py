from django.urls import path
from . import views

app_name = 'approvals'

urlpatterns = [
    path('', views.InventoryRequestListView.as_view(), name='list'),
    path('add/', views.InventoryRequestCreateView.as_view(), name='create'),
    path('<int:pk>/', views.InventoryRequestDetailView.as_view(), name='detail'),
    path('<int:pk>/approve/', views.approve_request, name='approve'),
    path('<int:pk>/reject/', views.reject_request, name='reject'),
]
