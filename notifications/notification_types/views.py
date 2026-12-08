from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from accounts.models import Role
from notifications.models import NotificationType


class CreateNotificationType(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = NotificationType
    fields = "__all__"
    template_name = "notifications/create_notification.html"

    def test_func(self) -> bool | None:
        return self.request.user.role in [Role.ADMIN, Role.SUPER_ADMIN]


class NotificationTypesList(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = NotificationType
    paginate_by = 10
    context_object_name = "types"
    template_name = "notifications/notification_types_list.html"

    def test_func(self) -> bool | None:
        return self.request.user.role in [Role.ADMIN, Role.SUPER_ADMIN]


class NotificationTypeUpdate(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = NotificationType
    fields = "__all__"
    template_name = "notifications/create_notification.html"
    success_url = reverse_lazy("notifications:notification_types_list")

    def test_func(self) -> bool | None:
        return self.request.user.role in [Role.ADMIN, Role.SUPER_ADMIN]


class DeleteNotificationType(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = NotificationType
    template_name = "delete.html"
    success_url = reverse_lazy("notifications:notification_types_list")

    def test_func(self) -> bool | None:
        return self.request.user.role in [Role.ADMIN, Role.SUPER_ADMIN]
