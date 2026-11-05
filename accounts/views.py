from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import LoginForm, UpdateUserForm, UserCreationForm
from .models import Role, User


class RegisterUser(CreateView):
    model = User
    template_name = "accounts/register_user.html"
    form_class = UserCreationForm
    success_url = reverse_lazy("index")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("index")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, _("شما با موفقیت ثبت شدید."))
        user = self.object

        login(self.request, user)

        return response

    def form_invalid(self, form):
        response = super().form_invalid(form)
        messages.error(self.request, _("لطفا مشکلات زیر را رفع کنید"))
        return response


class Login(LoginView):
    template_name = "login.html"
    redirect_authenticated_user = True
    next_page = reverse_lazy("index")
    form_class = LoginForm

    def form_valid(self, form):
        user = form.get_user()
        response = super().form_valid(form)
        messages.success(
            self.request, _("%(full_name)s خوش آمدید") % {"full_name": user}
        )
        return response

    def form_invalid(self, form):
        response = super().form_invalid(form)
        messages.error(self.request, _("لطفا مشکلات زیر را رفع کنید"))
        return response


class Logout(LogoutView):
    next_page = reverse_lazy("index")

    def dispatch(self, request, *args, **kwargs):
        messages.success(request, _("شما با موفقیت خارج شدید."))
        return super().dispatch(request, *args, **kwargs)


class UpdateUser(
    LoginRequiredMixin,
    UpdateView,
):
    model = User
    template_name = "accounts/register_user.html"
    success_url = reverse_lazy("index")
    form_class = UpdateUserForm

    def get_object(self):
        return self.request.user

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, _("پروفایل شما با موفقیت به‌روزرسانی شد."))
        return response

    def form_invalid(self, form):
        response = super().form_invalid(form)
        messages.error(self.request, _("لطفا مشکلات زیر را رفع کنید"))
        return response

    def get_login_url(self):
        return reverse_lazy("accounts:login")


class DeleteAccount(LoginRequiredMixin, DeleteView):
    model = User
    template_name = "accounts/delete_account.html"
    success_url = reverse_lazy("index")

    def get_object(self):
        return self.request.user

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, _("حساب‌کاربری شما با موفقیت حذف شد."))
        return response


class Profile(LoginRequiredMixin, DetailView):
    model = User
    template_name = "accounts/profile.html"
    context_object_name = "user"

    def get_object(self):
        return self.request.user


class GetAdminMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):

        if request.user.is_authenticated and request.user.role not in (
            Role.ADMIN,
            Role.SUPER_ADMIN,
        ):
            return HttpResponseForbidden(_("شما به این صفحه دسترسی ندارید."))

        return super().dispatch(request, *args, **kwargs)


class UserDetail(GetAdminMixin, DetailView):
    model = User
    template_name = "accounts/profile.html"
    context_object_name = "user"


class DeleteUser(GetAdminMixin, DeleteView):
    model = User
    template_name = "delete.html"
    success_url = reverse_lazy("dashboard:admin_dashboard")

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)

        if not self.can_delete_user(self.request.user, obj):
            raise PermissionDenied()

        return obj

    def can_delete_user(self, requester, target):
        if requester.role == Role.SUPER_ADMIN:
            return target.role != Role.SUPER_ADMIN

        if requester.role == Role.ADMIN:
            return target.role not in (
                Role.ADMIN,
                Role.SUPER_ADMIN,
            )

        return False


class DisableUser(GetAdminMixin, UpdateView):
    model = User
    template_name = "accounts/profile.html"
    fields = ["is_active"]

    def get_success_url(self):
        return self.get_object().profile.get_absolute_url()

    def form_valid(self, form):

        response = super().form_valid(form)
        if form.cleaned_data.get("is_active"):
            messages.success(self.request, _("کاربر با موفقیت فعال شد."))
        else:
            messages.success(self.request, _("کاربر با موفقیت غیرفعال شد."))

        return response


class UsersList(GetAdminMixin, ListView):
    model = User
    template_name = "accounts/users_list.html"
    context_object_name = "users"
    paginate_by = 20

    def get_queryset(self):
        name = (
            self.request.GET.get("name")
            if self.request.GET.get("name") is not None
            else ""
        )

        role = self.request.GET.get("role")

        users = User.objects.filter(
            Q(first_name__contains=name) | Q(last_name__contains=name)
        )

        roles = {
            "super_admin": 1,
            "admin": 2,
            "owner": 3,
            "customer": 4,
        }

        role = roles.get(role)
        if role:
            users = users.filter(role=role)

        return users
