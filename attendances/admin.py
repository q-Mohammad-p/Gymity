from django.contrib import admin

from .models import Attendance


class AdminAttendance(admin.ModelAdmin):
    list_display = ["member", "status", "date"]


admin.site.register(Attendance, AdminAttendance)
