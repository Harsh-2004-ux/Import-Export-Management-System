from django.urls import path
from . import views

app_name = 'imports'

urlpatterns = [
    path('', views.ImportListView.as_view(), name='list'),
    path('add/', views.ImportCreateView.as_view(), name='create'),
    path('<int:pk>/', views.ImportDetailView.as_view(), name='detail'),
    path('<int:pk>/edit/', views.ImportUpdateView.as_view(), name='update'),
    path('<int:pk>/delete/', views.ImportDeleteView.as_view(), name='delete'),
]
