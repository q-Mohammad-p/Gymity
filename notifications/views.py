from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from django.views.generic.edit import DeleteView

from accounts.models import Role

from .forms import NotificationCreationForm
from .models import Notification
from .services.notifications_serviece import send_notification


class CreateNotification(LoginRequiredMixin, CreateView):
    model = Notification
    form_class = NotificationCreationForm
    success_url = reverse_lazy("dashboard:admin_dashboard")
    template_name = "notifications/create_notification.html"

    def form_valid(self, form):
        form.instance.creator = self.request.user

        recipient_role = form.cleaned_data.get("recipient_role")

        if recipient_role:
            response = super().form_valid(form)

        else:
            form.add_error("recipient_role", _("نقش انتخاب شده معتبر نیست."))
            return self.form_invalid(form)

        transaction.on_commit(lambda: send_notification(self.object, recipient_role))
        return response


class NotificationsList(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Notification
    template_name = "notifications/notifications_list.html"
    context_object_name = "notifications"
    paginate_by = 15

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.role not in [
            Role.ADMIN,
            Role.SUPER_ADMIN,
        ]:
            return redirect("notifications:notifications_inbox")
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Notification.objects.select_related("creator")

    def test_func(self) -> bool | None:
        return self.request.user.role in [Role.ADMIN, Role.SUPER_ADMIN]


class NotificationDetail(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Notification
    template_name = "notifications/notification_details.html"
    context_object_name = "notification"

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .annotate(
                in_app_notification_recipients_count=Count("recipients"),
                unread_count=Count(
                    "recipients",
                    filter=Q(recipients__is_read=False),
                ),
            )
        )

    def test_func(self) -> bool | None:
        return self.request.user.role in [Role.ADMIN, Role.SUPER_ADMIN]


class UpdateNotification(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Notification
    template_name = "notifications/create_notification.html"
    context_object_name = "notification"
    form_class = NotificationCreationForm

    def get_success_url(self) -> str:
        return self.object.get_absolute_url()

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, _("اعلان با موفقیت ویرایش شد."))
        return response

    def test_func(self) -> bool | None:
        return self.request.user.role in [Role.ADMIN, Role.SUPER_ADMIN]


class DeleteNotification(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Notification
    template_name = "delete.html"
    success_url = reverse_lazy("notifications:notifications_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, _("اعلان با موفقیت حذف شد."))
        return response

    def test_func(self) -> bool | None:
        return self.request.user.role in [Role.ADMIN, Role.SUPER_ADMIN]
