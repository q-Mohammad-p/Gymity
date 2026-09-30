from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, DeleteView, DetailView, UpdateView

from .forms import LoginForm, UpdateUserForm, UserCreationForm
from .models import User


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
