from rest_framework import generics
from .models import Holiday, WeeklyHoliday
from .serializers import (
    HolidaySerializer,
    WeeklyHolidaySerializer
)


# Holiday List and Create
class HolidayListCreateAPIView(generics.ListCreateAPIView):
    queryset = Holiday.objects.all()
    serializer_class = HolidaySerializer


# Holiday Retrieve, Update and Delete
class HolidayDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Holiday.objects.all()
    serializer_class = HolidaySerializer


# Weekly Holiday List and Create
class WeeklyHolidayListCreateAPIView(generics.ListCreateAPIView):
    queryset = WeeklyHoliday.objects.all()
    serializer_class = WeeklyHolidaySerializer


# Weekly Holiday Retrieve, Update and Delete
class WeeklyHolidayDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = WeeklyHoliday.objects.all()
    serializer_class = WeeklyHolidaySerializer
