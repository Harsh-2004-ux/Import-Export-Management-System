from django.urls import path
from . import views

app_name = 'exports'

urlpatterns = [
    path('', views.ExportListView.as_view(), name='list'),
    path('add/', views.ExportCreateView.as_view(), name='create'),
    path('<int:pk>/', views.ExportDetailView.as_view(), name='detail'),
    path('<int:pk>/edit/', views.ExportUpdateView.as_view(), name='update'),
    path('<int:pk>/delete/', views.ExportDeleteView.as_view(), name='delete'),
]
