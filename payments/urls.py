from django.urls import path
from . import views

app_name = "payments"

urlpatterns = [path("<int:pk>/", views.CreatePayment.as_view(), name="add-payment")]
