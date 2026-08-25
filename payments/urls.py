from django.urls import path
from . import views

urlpatterns = [path("", views.CreatePayment.as_view(), name="create_payment")]
