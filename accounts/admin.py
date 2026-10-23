from django.contrib import admin

from .models import Profile, User


class UserAdmin(admin.ModelAdmin):
    list_display = ["first_name", "last_name", "created", "role"]


admin.site.register(Profile)
admin.site.register(User, UserAdmin)
