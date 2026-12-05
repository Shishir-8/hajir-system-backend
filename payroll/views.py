
from datetime import date

from django.utils import timezone

from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from accounts.permissions import (
    IsAdmin,
    IsAdminOrManager,
)

from payroll.models import Payroll
from payroll.serializers import (
    PayrollSerializer,
    GeneratePayrollSerializer,
)
from payroll.services import generate_bulk_payroll


class GeneratePayrollAPIView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request):

        serializer = GeneratePayrollSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        month = serializer.validated_data["month"]
        year = serializer.validated_data["year"]

        # Only allow payroll for completed months
        today = timezone.localdate()

        if date(year, month, 1) >= date(today.year, today.month, 1):
            raise ValidationError({
                "month": "Payroll can only be generated for completed months."
            })

        result = generate_bulk_payroll(
            year=year,
            month=month,
        )

        generated_payrolls = PayrollSerializer(
            result["results"],
            many=True,
        ).data

        return Response(
            {
                "generated": result["generated"],
                "skipped": result["skipped"],
                "failed": result["failed"],
                "results": generated_payrolls,
                "skipped_employees": result["skipped_employees"],
                "failed_employees": result["failed_employees"],
            },
            status=status.HTTP_200_OK,
        )


class PayrollListAPIView(generics.ListAPIView):
    serializer_class = PayrollSerializer
    permission_classes = [IsAdminOrManager]

    queryset = Payroll.objects.select_related(
        "employee",
        "employee__user",
    ).all()

    def get_queryset(self):
        queryset = super().get_queryset()

        month = self.request.query_params.get("month")
        year = self.request.query_params.get("year")
        employee = self.request.query_params.get("employee")

        if month:
            queryset = queryset.filter(month=month)

        if year:
            queryset = queryset.filter(year=year)

        if employee:
            queryset = queryset.filter(employee_id=employee)

        return queryset


class PayrollDetailAPIView(generics.RetrieveAPIView):
    serializer_class = PayrollSerializer
    permission_classes = [IsAdminOrManager]

    queryset = Payroll.objects.select_related(
        "employee",
        "employee__user",
    ).all()
