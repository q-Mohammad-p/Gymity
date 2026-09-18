from django.contrib import admin

from .models import City, County, Gym, Province, SportType


class CityAdmin(admin.ModelAdmin):
    search_fields = ["name"]
    list_display = ["name", "county"]


class CountyAdmin(admin.ModelAdmin):
    search_fields = ["name"]
    list_display = ["name", "province"]
    list_filter = ["province"]


admin.site.register(Gym)
admin.site.register(SportType)
admin.site.register(Province)
admin.site.register(County, CountyAdmin)
admin.site.register(City, CityAdmin)
