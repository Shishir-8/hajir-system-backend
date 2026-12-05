
from django.urls import path

from payroll.views import (
    GeneratePayrollAPIView,
    PayrollListAPIView,
    PayrollDetailAPIView,
)

urlpatterns = [
    path(
        "generate/",
        GeneratePayrollAPIView.as_view(),
        name="generate-payroll",
    ),
    path(
        "",
        PayrollListAPIView.as_view(),
        name="payroll-list",
    ),
    path(
        "<int:pk>/",
        PayrollDetailAPIView.as_view(),
        name="payroll-detail",
    ),
]
