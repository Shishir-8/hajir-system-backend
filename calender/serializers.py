
from rest_framework import serializers
from .models import Holiday, WeeklyHoliday


class HolidaySerializer(serializers.ModelSerializer):
    class Meta:
        model = Holiday
        fields = "__all__"
        read_only_fields = ["id", "created_at", "updated_at"]


class WeeklyHolidaySerializer(serializers.ModelSerializer):
    class Meta:
        model = WeeklyHoliday
        fields = "__all__"
        read_only_fields = ["id"]
