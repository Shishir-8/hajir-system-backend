from rest_framework import serializers
from employees.models import Employee
from payroll.models import Payroll


class PayrollSerializer(serializers.ModelSerializer):
    employee_name = serializers.SerializerMethodField()

    class Meta:
        model = Payroll
        fields = [
            "id",
            "employee",
            "employee_name",
            "month",
            "year",
            "basic_salary",
            "allowance",
            "working_days",
            "present_days",
            "half_days",
            "paid_leave_days",
            "unpaid_leave_days",
            "absent_days",
            "attendance_deduction",
            "other_deduction",
            "deduction",
            "net_salary",
            "status",
            "paid_at",
            "created_at",
        ]

        read_only_fields = fields

    def get_employee_name(self, obj):
        user = obj.employee.user
        return user.full_name or user.email


class GeneratePayrollSerializer(serializers.Serializer):
    month = serializers.IntegerField(min_value=1, max_value=12)
    year = serializers.IntegerField(min_value=2000, max_value=9999)
