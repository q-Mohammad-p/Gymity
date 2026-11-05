from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.db.models.aggregates import Count
from django.http import HttpResponseForbidden
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, TemplateView

from accounts.models import Role, User
from dashboard.admins.forms import AdminCreationForm
from gyms.models import Gym


class AdminDashboard(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/admin_dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["gyms_count"] = Gym.objects.count()
        context["user_details"] = User.objects.all().aggregate(
            gym_owners_count=Count("pk", filter=Q(role=Role.GYM_OWNER.value)),
            customers_count=Count("pk", filter=Q(role=Role.CUSTOMER.value)),
            admin_count=Count("pk", filter=Q(role=Role.ADMIN.value)),
            super_admin_count=Count("pk", filter=Q(role=Role.SUPER_ADMIN.value)),
        )

        today = timezone.localdate()
        start_date = today - timedelta(days=29)

        context["past_30_days_new_users"] = (
            User.objects.filter(
                created__date__gte=start_date,
                created__date__lte=today,
            )
            .values("created__date")
            .annotate(
                gym_owners_count=Count(
                    "pk",
                    filter=Q(role=Role.GYM_OWNER),
                ),
                customers_count=Count(
                    "pk",
                    filter=Q(role=Role.CUSTOMER),
                ),
                admins_count=Count(
                    "pk",
                    filter=Q(role=Role.ADMIN),
                ),
                super_admins_count=Count(
                    "pk",
                    filter=Q(role=Role.SUPER_ADMIN),
                ),
            )
            .order_by("created__date")
        )

        context["past_30_days_new_gyms"] = (
            Gym.objects.filter(
                created__date__gte=start_date,
                created__date__lte=today,
            )
            .values("created__date")
            .annotate(gyms_count=Count("pk"))
        )

        return context


class CrateAdminUser(LoginRequiredMixin, CreateView):
    model = User
    template_name = "accounts/register_user.html"
    form_class = AdminCreationForm
    success_url = reverse_lazy("admin_dashboard")

    def dispatch(self, request, *args, **kwargs):

        if request.user.is_authenticated and request.user.role != Role.SUPER_ADMIN:
            return HttpResponseForbidden(_("شما یه این صفحه دسترسی ندارید."))

        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        data = form.cleaned_data
        User.objects.create_user(
            first_name=data["first_name"],
            last_name=data["last_name"],
            phone_number=data["phone_number"],
            role=data["role"],
            password=data["password1"],
        )

        messages.success(
            self.request,
            _("کاربر با موفقیت ساخته شد."),
        )
        return redirect("dashboard:admin_dashboard")
