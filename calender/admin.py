from django.contrib import admin
from .models import Holiday, WeeklyHoliday


@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    list_display = ("name", "date", "holiday_type", "created_at")
    list_filter = ("holiday_type", "date")
    search_fields = ("name", "description")
    ordering = ("date",)


@admin.register(WeeklyHoliday)
class WeeklyHolidayAdmin(admin.ModelAdmin):
    list_display = ("day",)
    ordering = ("day",)