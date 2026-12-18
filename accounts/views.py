from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.views import LoginView, PasswordResetView, PasswordResetDoneView, \
    PasswordResetConfirmView, PasswordResetCompleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import UpdateView, ListView, CreateView

from core.mixins import OwnerRequiredMixin
from .forms import IEMSLoginForm, ProfileForm, ManagerCreateForm, IEMSPasswordResetForm, IEMSSetPasswordForm
from .models import User


class IEMSLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = IEMSLoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        remember = form.cleaned_data.get('remember_me')
        response = super().form_valid(form)
        if not remember:
            self.request.session.set_expiry(0)  # expire on browser close
        messages.success(self.request, f"Welcome back, {self.request.user.get_full_name() or self.request.user.username}!")
        return response

    def form_invalid(self, form):
        messages.error(self.request, "Invalid username or password.")
        return super().form_invalid(form)


def logout_view(request):
    auth_logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('accounts:login')


class ProfileView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileForm
    template_name = 'accounts/profile.html'
    success_url = reverse_lazy('accounts:profile')

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Profile updated successfully.")
        return super().form_valid(form)


class UserManagementListView(OwnerRequiredMixin, ListView):
    """Owner-only: manage Managers & Employees (create / activate / deactivate)."""
    model = User
    template_name = 'accounts/user_list.html'
    context_object_name = 'users'
    paginate_by = 20

    def get_queryset(self):
        qs = User.objects.exclude(username='owner@').order_by('role', 'username')
        role = self.request.GET.get('role')
        q = self.request.GET.get('q')
        if role:
            qs = qs.filter(role=role)
        if q:
            qs = qs.filter(username__icontains=q)
        return qs


class UserCreateView(OwnerRequiredMixin, CreateView):
    model = User
    form_class = ManagerCreateForm
    template_name = 'accounts/user_form.html'
    success_url = reverse_lazy('accounts:user_list')

    def form_valid(self, form):
        role = self.request.POST.get('role', User.MANAGER)
        user = form.save(role=role)
        messages.success(self.request, f"{user.get_role_display()} account created for {user.username}.")
        return redirect(self.success_url)


def toggle_user_active(request, pk):
    if not request.user.is_authenticated or request.user.role != User.OWNER:
        messages.error(request, "Only the Owner can change account status.")
        return redirect('dashboard:redirect')
    user = User.objects.get(pk=pk)
    if user.username == 'owner@':
        messages.error(request, "The Owner account cannot be deactivated.")
        return redirect('accounts:user_list')
    user.is_active = not user.is_active
    user.save()
    messages.success(request, f"{user.username} is now {'active' if user.is_active else 'inactive'}.")
    return redirect('accounts:user_list')


def change_user_role(request, pk):
    if not request.user.is_authenticated or request.user.role != User.OWNER:
        messages.error(request, "Only the Owner can change roles.")
        return redirect('dashboard:redirect')
    user = User.objects.get(pk=pk)
    new_role = request.POST.get('role')
    if user.username == 'owner@':
        messages.error(request, "The Owner role cannot be changed.")
    elif new_role in dict(User.ROLE_CHOICES):
        user.role = new_role
        user.save()
        messages.success(request, f"{user.username}'s role changed to {user.get_role_display()}.")
    return redirect('accounts:user_list')


class IEMSPasswordResetView(PasswordResetView):
    template_name = 'accounts/password_reset.html'
    email_template_name = 'accounts/password_reset_email.html'
    subject_template_name = 'accounts/password_reset_subject.txt'
    form_class = IEMSPasswordResetForm
    success_url = reverse_lazy('accounts:password_reset_done')


class IEMSPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'accounts/password_reset_done.html'


class IEMSPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'accounts/password_reset_confirm.html'
    form_class = IEMSSetPasswordForm
    success_url = reverse_lazy('accounts:password_reset_complete')


class IEMSPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'accounts/password_reset_complete.html'
