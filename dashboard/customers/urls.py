from django.urls import path

from . import views

urlpatterns = [ 
    path(
        "",
        views.CustomersDashboard.as_view(),
        name="customer_dashboard",
    )
]
