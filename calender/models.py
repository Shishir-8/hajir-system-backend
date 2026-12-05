from django.db import models

class HolidayType(models.TextChoices):
    PUBLIC = "PUBLIC", "Public Holiday"
    COMPANY = "COMPANY", "Company Holiday"


class Holiday(models.Model):
    name = models.CharField(max_length=150)
    date = models.DateField(unique=True)

    holiday_type = models.CharField(
        max_length=10,
        choices=HolidayType.choices,
        default=HolidayType.PUBLIC
    )

    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.date}"


class WeeklyHoliday(models.Model):
    WEEKDAYS = [
        (0, "Monday"),
        (1, "Tuesday"),
        (2, "Wednesday"),
        (3, "Thursday"),
        (4, "Friday"),
        (5, "Saturday"),
        (6, "Sunday"),
    ]

    day = models.PositiveSmallIntegerField(
        choices=WEEKDAYS,
        unique=True
    )

    def __str__(self):
        return self.get_day_display()