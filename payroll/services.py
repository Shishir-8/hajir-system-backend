
import calendar
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction

from attendance.models import (
    Attendance,
    AttendanceStatus,
    WorkingDayType,
)

from calender.models import WeeklyHoliday, Holiday
from leaves.models import Leave, LeaveStatus, LeaveType

from employees.models import Employee
from payroll.models import EmployeeSalary, Payroll, PayrollStatus


def calculate_payroll(
    basic_salary,
    allowance,
    working_days,
    absent_days,
    unpaid_leave_days,
    half_days=0,
    other_deduction=0,
):
    if working_days <= 0:
        raise ValueError("Working days must be greater than zero.")

    basic_salary = Decimal(str(basic_salary))
    allowance = Decimal(str(allowance))
    other_deduction = Decimal(str(other_deduction))

    daily_salary = (
        basic_salary + allowance
    ) / Decimal(working_days)

    deduction_days = (
        Decimal(absent_days)
        + Decimal(unpaid_leave_days)
        + Decimal(half_days) * Decimal("0.5")
    )

    attendance_deduction = (
        daily_salary * deduction_days
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    total_deduction = attendance_deduction + other_deduction

    net_salary = (
        basic_salary + allowance - total_deduction
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return {
        "attendance_deduction": attendance_deduction,
        "other_deduction": other_deduction,
        "deduction": total_deduction,
        "net_salary": net_salary,
    }


def get_monthly_attendance(employee, year, month):

    start_date = date(year, month, 1)
    last_day = calendar.monthrange(year, month)[1]
    end_date = date(year, month, last_day)

    weekly_holidays = set(
        WeeklyHoliday.objects.values_list("day", flat=True)
    )

    holidays = set(
        Holiday.objects.filter(
            date__range=(start_date, end_date)
        ).values_list("date", flat=True)
    )

    attendances = Attendance.objects.filter(
        employee=employee,
        date__range=(start_date, end_date)
    )

    attendance_map = {
        item.date: item for item in attendances
    }

    approved_leaves = Leave.objects.filter(
        employee=employee,
        status=LeaveStatus.APPROVED,
        start_date__lte=end_date,
        end_date__gte=start_date,
    )

    leave_map = {}

    for leave in approved_leaves:
        current = max(leave.start_date, start_date)
        last = min(leave.end_date, end_date)

        while current <= min(leave.end_date, end_date):
            leave_map[current] = leave
            current += timedelta(days=1)

    working_days = 0
    present_days = 0
    half_days = 0
    absent_days = 0
    paid_leave_days = 0
    unpaid_leave_days = 0

    current_date = start_date

    while current_date <= end_date:

        if (
            current_date.weekday() in weekly_holidays
            or current_date in holidays
        ):
            current_date += timedelta(days=1)
            continue

        attendance = attendance_map.get(current_date)
        leave = leave_map.get(current_date)

        if attendance and attendance.status == AttendanceStatus.HOLIDAY:
            current_date += timedelta(days=1)
            continue

        if attendance and attendance.status == AttendanceStatus.IN_PROGRESS:
            raise ValueError(
                f"Attendance is incomplete on {current_date}."
            )

        if attendance is None and leave:
            working_days += 1

            if leave.leave_type == LeaveType.UNPAID:
                unpaid_leave_days += 1
            else:
                paid_leave_days += 1

        elif attendance is None:
            working_days += 1
            absent_days += 1

        elif attendance.status in [
            AttendanceStatus.PRESENT,
            AttendanceStatus.LATE,
        ]:
            working_days += 1

            if attendance.working_day_type == WorkingDayType.HALF_DAY:
                half_days += 1

            elif attendance.working_day_type == WorkingDayType.FULL_DAY:
                present_days += 1

            else:
                raise ValueError(
                    f"Working day type is missing on {current_date}."
                )

        elif attendance.status == AttendanceStatus.ABSENT:
            working_days += 1
            absent_days += 1

        elif attendance.status == AttendanceStatus.ON_LEAVE:

            if not leave:
                raise ValueError(
                    f"Approved leave not found on {current_date}."
                )

            working_days += 1

            if leave.leave_type == LeaveType.UNPAID:
                unpaid_leave_days += 1
            else:
                paid_leave_days += 1

        else:
            raise ValueError(
                f"Invalid attendance status on {current_date}."
            )

        current_date += timedelta(days=1)

    return {
        "working_days": working_days,
        "present_days": present_days,
        "half_days": half_days,
        "absent_days": absent_days,
        "paid_leave_days": paid_leave_days,
        "unpaid_leave_days": unpaid_leave_days,
    }


@transaction.atomic
def generate_employee_payroll(employee, year, month):

    payroll, created = Payroll.objects.get_or_create(
        employee=employee,
        year=year,
        month=month,
        defaults={
            "basic_salary": 0,
            "allowance": 0,
            "net_salary": 0,
        },
    )

    if not created and payroll.status == PayrollStatus.PAID:
        raise ValueError(
            f"Payroll already paid for {employee}."
        )

    salary = EmployeeSalary.objects.filter(
        employee=employee
    ).first()

    if not salary:
        raise ValueError(
            f"Salary information not found for {employee}."
        )

    attendance_data = get_monthly_attendance(
        employee=employee,
        year=year,
        month=month,
    )

    calculation = calculate_payroll(
        basic_salary=salary.basic_salary,
        allowance=salary.allowance,
        working_days=attendance_data["working_days"],
        absent_days=attendance_data["absent_days"],
        unpaid_leave_days=attendance_data["unpaid_leave_days"],
        half_days=attendance_data["half_days"],
    )

    payroll.basic_salary = salary.basic_salary
    payroll.allowance = salary.allowance

    payroll.working_days = attendance_data["working_days"]
    payroll.present_days = attendance_data["present_days"]
    payroll.half_days = attendance_data["half_days"]
    payroll.absent_days = attendance_data["absent_days"]
    payroll.paid_leave_days = attendance_data["paid_leave_days"]
    payroll.unpaid_leave_days = attendance_data["unpaid_leave_days"]

    payroll.attendance_deduction = calculation["attendance_deduction"]
    payroll.other_deduction = calculation["other_deduction"]
    payroll.deduction = calculation["deduction"]
    payroll.net_salary = calculation["net_salary"]

    payroll.status = PayrollStatus.PENDING

    payroll.save()

    return payroll


def generate_bulk_payroll(year, month):

    employees = Employee.objects.filter(
        employment_status="ACTIVE"
    )

    generated = []
    skipped = []
    failed = []

    for employee in employees:

        existing_payroll = Payroll.objects.filter(
            employee=employee,
            year=year,
            month=month,
        ).first()

        if existing_payroll and existing_payroll.status == PayrollStatus.PAID:
            skipped.append({
                "employee": employee.id,
                "reason": "Payroll already paid."
            })
            continue

        if existing_payroll:
            skipped.append({
                "employee": employee.id,
                "reason": "Payroll already generated."
            })
            continue

        try:
            payroll = generate_employee_payroll(
                employee=employee,
                year=year,
                month=month,
            )

            generated.append(payroll)

        except Exception as error:
            failed.append({
                "employee": employee.id,
                "reason": str(error),
            })

    return {
        "generated": len(generated),
        "skipped": len(skipped),
        "failed": len(failed),
        "results": generated,
        "skipped_employees": skipped,
        "failed_employees": failed,
    }
