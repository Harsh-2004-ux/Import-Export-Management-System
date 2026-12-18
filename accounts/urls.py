from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.IEMSLoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.ProfileView.as_view(), name='profile'),

    path('users/', views.UserManagementListView.as_view(), name='user_list'),
    path('users/create/', views.UserCreateView.as_view(), name='user_create'),
    path('users/<int:pk>/toggle/', views.toggle_user_active, name='user_toggle'),
    path('users/<int:pk>/role/', views.change_user_role, name='user_role'),

    path('password-reset/', views.IEMSPasswordResetView.as_view(), name='password_reset'),
    path('password-reset/done/', views.IEMSPasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', views.IEMSPasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', views.IEMSPasswordResetCompleteView.as_view(), name='password_reset_complete'),
]
