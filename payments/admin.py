from django.contrib import admin

from .models import Payment


class AdminPayment(admin.ModelAdmin):
    list_display = ["membership", "paid_at", "amount"]


admin.site.register(Payment, AdminPayment)
