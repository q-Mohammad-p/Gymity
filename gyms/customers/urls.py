from django.urls import path

from . import views

urlpatterns = [path("my-gyms/", views.MyGymsList.as_view(), name="my_gyms_list")]
