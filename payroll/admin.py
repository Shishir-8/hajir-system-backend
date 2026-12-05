
from django.contrib import admin
from .models import EmployeeSalary, Payroll


@admin.register(EmployeeSalary)
class EmployeeSalaryAdmin(admin.ModelAdmin):
    list_display = (
        "employee",
        "basic_salary",
        "allowance",
        "updated_at",
    )
    search_fields = (
        "employee__user__first_name",
        "employee__user__last_name",
    )


@admin.register(Payroll)
class PayrollAdmin(admin.ModelAdmin):
    list_display = (
        "employee",
        "month",
        "year",
        "basic_salary",
        "allowance",
        "deduction",
        "net_salary",
        "status",
    )

    list_filter = ("year", "month", "status")

    search_fields = (
        "employee__user__first_name",
        "employee__user__last_name",
    )

    readonly_fields = ("created_at", "paid_at")
