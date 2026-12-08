from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import DeleteView, DetailView, ListView

from notifications.models import NotificationRecipient


class NotificationInbox(LoginRequiredMixin, ListView):
    model = NotificationRecipient
    template_name = "notifications/notifications_inbox.html"
    context_object_name = "notifications"

    def get_queryset(self):
        return (
            NotificationRecipient.objects.filter(user=self.request.user)
            .select_related("notification")
            .order_by("-created")
        )


class NotificationRecipientDetails(LoginRequiredMixin, DetailView):
    model = NotificationRecipient
    template_name = "notifications/notification_recipient_details.html"
    context_object_name = "notification"

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if obj.is_read:
            return obj
        obj.is_read = True
        obj.save()
        return obj


class DeleteNotificationRecipient(LoginRequiredMixin, DeleteView):
    model = NotificationRecipient
    template_name = "notifications/notification_recipient_details.html"

    success_url = reverse_lazy("notifications:notifications_inbox")

    def get_queryset(self):
        return NotificationRecipient.objects.filter(user=self.request.user)
