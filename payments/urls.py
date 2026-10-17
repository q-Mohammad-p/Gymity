from django.urls import path
from . import views

app_name = "payments"

urlpatterns = [
    path("<int:pk>/", views.CreatePayment.as_view(), name="add-payment"),
    path(
        "<int:membership_pk>/payment/<int:pk>/update/",
        views.UpdatePayment.as_view(),
        name="update_payment",
    ),
    path(
        "<int:membership_pk>/payment/<int:pk>/delete/",
        views.DeletePayment.as_view(),
        name="delete_payment",
    ),
]
