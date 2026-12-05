
from datetime import timedelta

from django.db.models import Count, Q
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response

from accounts.permissions import IsAdmin

from employees.models import Employee
from attendance.models import Attendance, AttendanceStatus
from leaves.models import Leave, LeaveStatus


class AdminStatsView(APIView):

    permission_classes = [IsAdmin]

    def get(self, request):

        today = timezone.localdate()

        # ==================================
        # 1. STATISTICS CARDS
        # ==================================

        stats = {
            "total_employees": Employee.objects.count(),

            "total_departments": Employee.objects.values(
                "department"
            ).distinct().exclude(
                department__isnull=True
            ).count(),

            "absent_today": Attendance.objects.filter(
                date=today,
                status=AttendanceStatus.ABSENT
            ).count(),

            "leave_today": Attendance.objects.filter(
                date=today,
                status=AttendanceStatus.ON_LEAVE
            ).count(),
        }

        # ==================================
        # 2. ATTENDANCE TRENDS (LAST 7 DAYS)
        # ==================================

        start_date = today - timedelta(days=6)

        attendance_records = Attendance.objects.filter(
            date__range=[start_date, today]
        ).values("date").annotate(
            present=Count(
                "id",
                filter=Q(
                    status__in=[
                        AttendanceStatus.PRESENT,
                        AttendanceStatus.LATE,
                    ]
                )
            ),
            absent=Count(
                "id",
                filter=Q(status=AttendanceStatus.ABSENT)
            ),
            late=Count(
                "id",
                filter=Q(status=AttendanceStatus.LATE)
            ),
            on_leave=Count(
                "id",
                filter=Q(status=AttendanceStatus.ON_LEAVE)
            ),
        ).order_by("date")

        attendance_map = {
            item["date"]: item
            for item in attendance_records
        }

        attendance_trends = []

        for i in range(7):

            current_date = start_date + timedelta(days=i)

            record = attendance_map.get(current_date, {})

            attendance_trends.append({
                "date": current_date.isoformat(),
                "present": record.get("present", 0),
                "absent": record.get("absent", 0),
                "late": record.get("late", 0),
                "on_leave": record.get("on_leave", 0),
            })

        # ==================================
        # 3. ATTENDANCE DISTRIBUTION
        # ==================================

        attendance_stats = Attendance.objects.filter(
            date=today
        ).aggregate(
            present=Count(
                "id",
                filter=Q(status=AttendanceStatus.PRESENT)
            ),
            absent=Count(
                "id",
                filter=Q(status=AttendanceStatus.ABSENT)
            ),
            late=Count(
                "id",
                filter=Q(status=AttendanceStatus.LATE)
            ),
            on_leave=Count(
                "id",
                filter=Q(status=AttendanceStatus.ON_LEAVE)
            ),
        )

        attendance_distribution = [
            {
                "status": "Present",
                "count": attendance_stats["present"],
            },
            {
                "status": "Late",
                "count": attendance_stats["late"],
            },
            {
                "status": "Absent",
                "count": attendance_stats["absent"],
            },
            {
                "status": "On Leave",
                "count": attendance_stats["on_leave"],
            },
        ]

        # ==================================
        # 4. DEPARTMENT DISTRIBUTION
        # ==================================

        department_distribution = list(
            Employee.objects.filter(
                department__isnull=False
            ).values(
                "department__name"
            ).annotate(
                employees=Count("id")
            ).order_by("-employees")
        )

        department_distribution = [
            {
                "department": item["department__name"],
                "employees": item["employees"],
            }
            for item in department_distribution
        ]

        # ==================================
        # 5. LEAVE DISTRIBUTION (CURRENT MONTH)
        # ==================================

        leaves = Leave.objects.filter(
            start_date__year=today.year,
            start_date__month=today.month
        ).aggregate(
            pending=Count(
                "id",
                filter=Q(status=LeaveStatus.PENDING)
            ),
            approved=Count(
                "id",
                filter=Q(status=LeaveStatus.APPROVED)
            ),
            rejected=Count(
                "id",
                filter=Q(status=LeaveStatus.REJECTED)
            ),
        )

        leave_distribution = [
            {
                "status": "Approved",
                "count": leaves["approved"],
            },
            {
                "status": "Pending",
                "count": leaves["pending"],
            },
            {
                "status": "Rejected",
                "count": leaves["rejected"],
            },
        ]

        # ==================================
        # 6. RECENTLY ADDED EMPLOYEES
        # ==================================

        recent_employees = Employee.objects.select_related(
            "user",
            "department"
        ).order_by("-joining_date")[:5]

        recent_employees_data = []

        for employee in recent_employees:

            recent_employees_data.append({
                "id": employee.id,
                "name": employee.user.full_name,
                "email": employee.user.email,
                "department": (
                    employee.department.name
                    if employee.department else None
                ),
                "designation": employee.designation,
                "joining_date": employee.joining_date,
            })

        # ==================================
        # FINAL RESPONSE
        # ==================================

        return Response({
            "stats": stats,
            "attendance_trends": attendance_trends,
            "attendance_distribution": attendance_distribution,
            "department_distribution": department_distribution,
            "leave_distribution": leave_distribution,
            "recent_employees": recent_employees_data,
        })
