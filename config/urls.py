
from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    # authentication urls
    path('api/auth/', include('accounts.urls')),
    path('api/employees/', include('employees.urls')),
    path('api/departments/', include('departments.urls')),
    path('api/attendance/', include('attendance.urls')),
    path('api/calender/', include('calender.urls')),
    path('api/leaves/', include('leaves.urls')),
    path("api/payroll/", include("payroll.urls")),

    path('api/dashboard/admin-stats/', views.AdminStatsView.as_view()),

]
