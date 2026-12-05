
from django.urls import path
from .views import (
    HolidayListCreateAPIView,
    HolidayDetailAPIView,
    WeeklyHolidayListCreateAPIView,
    WeeklyHolidayDetailAPIView,
)

urlpatterns = [
    # Holidays
    path("holidays/", HolidayListCreateAPIView.as_view()),
    path("holidays/<int:pk>/", HolidayDetailAPIView.as_view()),

    # Weekly Holidays
    path("weekly-holidays/", WeeklyHolidayListCreateAPIView.as_view()),
    path("weekly-holidays/<int:pk>/", WeeklyHolidayDetailAPIView.as_view()),
]
