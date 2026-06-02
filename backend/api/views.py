from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import AllowAny, IsAuthenticated, BasePermission
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User
from .models import UserProfile
from .models import Employee, Asset, LeaveRequest, Payroll
from .serializers import (
    RegisterSerializer, LoginSerializer,
    EmployeeSerializer, AssetSerializer, AssetStatusSerializer, LeaveRequestSerializer, PayrollSerializer,)

# from reportlab.lib.pagesizes import A5
# from reportlab.lib import colors
# from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
# from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
# from reportlab.lib.units import cm

from django.http import HttpResponse
import csv, io

from django.template.loader import render_to_string
from weasyprint import HTML


from django.db.models.functions import TruncDate, TruncMonth
from django.db.models import Count
# from collections import defaultdict

class IsHR(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and hasattr(request.user, "profile")
            and request.user.profile.role == "HR"
        )


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        role = user.profile.role if hasattr(user, "profile") else "EMPLOYEE"
        return Response({"id": user.id, "username": user.username, "email": user.email, "role": role})


class EmployeeListCreateView(generics.ListCreateAPIView):
    queryset = Employee.objects.all().order_by("id")
    serializer_class = EmployeeSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsHR()]


class EmployeeDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsHR()]


class AssetListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    queryset = Asset.objects.select_related("employee").all().order_by("id")
    serializer_class = AssetSerializer


class AddAssetForEmployeeView(APIView):
    permission_classes = [IsHR]

    def post(self, request, employee_id):
        try:
            employee = Employee.objects.get(id=employee_id)
        except Employee.DoesNotExist:
            return Response({"error": "Employee not found"}, status=status.HTTP_404_NOT_FOUND)

        data = request.data.copy()
        data["employee"] = employee.id
        serializer = AssetSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Asset added successfully", "asset": serializer.data}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AssetsByEmployeeView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AssetSerializer

    def get_queryset(self):
        employee_id = self.kwargs.get("employee_id")
        return Asset.objects.filter(employee_id=employee_id).select_related("employee").order_by("id")


class AssetDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsHR]
    queryset = Asset.objects.all()
    serializer_class = AssetSerializer


class AssetStatusUpdateView(APIView):
    permission_classes = [IsHR]

    def patch(self, request, pk):
        try:
            asset = Asset.objects.get(pk=pk)
        except Asset.DoesNotExist:
            return Response({"error": "Asset not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = AssetStatusSerializer(asset, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Asset status updated", "asset": AssetSerializer(asset).data})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LeaveRequestCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        employee_id = request.data.get("employee")
        try:
            employee = Employee.objects.get(id=employee_id)
        except Employee.DoesNotExist:
            return Response({"error": "Employee not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = LeaveRequestSerializer(data=request.data)
        if serializer.is_valid():
            leave = serializer.save()
            # Send email to HR
            try:
                hr_emails = list(
                    User.objects.filter(profile__role="HR").values_list("email", flat=True)
                )
                if hr_emails:
                    send_mail(
                        subject=f"Leave Request from {employee.username}",
                        message=(
                            f"Employee: {employee.username}\n"
                            f"Email: {employee.email}\n"
                            f"Leave Type: {leave.leave_type}\n"
                            f"From: {leave.from_date}\n"
                            f"To: {leave.to_date}\n"
                            f"Reason: {leave.reason}\n"
                        ),
                        from_email=settings.EMAIL_HOST_USER,
                        recipient_list=hr_emails,
                        fail_silently=True,
                    )
            except Exception:
                pass
            return Response(LeaveRequestSerializer(leave).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        employee_id = request.query_params.get("employee_id")
        if employee_id:
            leaves = LeaveRequest.objects.filter(employee_id=employee_id).order_by("-created_at")
        else:
            leaves = LeaveRequest.objects.all().order_by("-created_at")
        return Response(LeaveRequestSerializer(leaves, many=True).data)


class LeaveRequestListView(generics.ListAPIView):
    permission_classes = [IsHR]
    queryset = LeaveRequest.objects.select_related("employee").all().order_by("-created_at")
    serializer_class = LeaveRequestSerializer


class LeaveStatusUpdateView(APIView):
    permission_classes = [IsHR]

    def patch(self, request, pk):
        try:
            leave = LeaveRequest.objects.select_related("employee").get(pk=pk)
        except LeaveRequest.DoesNotExist:
            return Response({"error": "Leave request not found"}, status=status.HTTP_404_NOT_FOUND)

        new_status = request.data.get("status")
        if new_status not in ["Approved", "Rejected"]:
            return Response({"error": "Invalid status"}, status=status.HTTP_400_BAD_REQUEST)

        leave.status = new_status
        leave.save()

        # Send email to employee
        try:
            send_mail(
                subject=f"Leave Request {new_status}",
                message=(
                    f"Hello {leave.employee.username},\n\n"
                    f"Your {leave.leave_type} from {leave.from_date} to {leave.to_date} "
                    f"has been {new_status.upper()}.\n\n"
                    f"Regards,\nHR Team"
                ),
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[leave.employee.email],
                fail_silently=True,
            )
        except Exception:
            pass

        return Response(LeaveRequestSerializer(leave).data)


class BulkUploadView(APIView):
    permission_classes = [IsHR]

    def post(self, request):
        file = request.FILES.get("file")
        if not file:
            return Response({"error": "CSV file required"}, status=status.HTTP_400_BAD_REQUEST)

        
        decoded = file.read().decode("utf-8")
        reader = csv.DictReader(io.StringIO(decoded))

        created, skipped = [], []
        password = "123456"

        for row in reader:
            email = row.get("email", "").strip()
            username = row.get("username", row.get("name", "")).strip()
            if not email or not username:
                skipped.append(row)
                continue
            if User.objects.filter(email=email).exists() or Employee.objects.filter(email=email).exists():
                skipped.append(email)
                continue
            try:
                user = User.objects.create_user(username=username, email=email, password=password)
                
                UserProfile.objects.create(user=user, role="EMPLOYEE")
                employee = Employee.objects.create(
                    username=username,
                    email=email,
                    phone=row.get("phone", "").strip() or None,
                    location=row.get("location", "").strip() or None,
                    gender=row.get("gender", "").strip() or None,
                    dob=row.get("date_of_birth", row.get("dob", "")).strip() or None,
                    aadhar=row.get("aadhar", "").strip() or None,
                    position=row.get("position", "").strip() or None,
                    salary=row.get("salary", "").strip() or None,
                    experience=row.get("experience", "").strip() or None,
                )
                # Send welcome email
                try:
                    send_mail(
                        subject="Your Account Has Been Created",
                        message=(
                            f"Hello {username},\n\n"
                            f"Your account has been created by HR.\n\n"
                            f"Email    : {email}\n"
                            f"Password : {password}\n\n"
                            f"Login here: http://localhost:5173/login\n\n"
                            f"Please keep your credentials safe."
                        ),
                        from_email=settings.EMAIL_HOST_USER,
                        recipient_list=[email],
                        fail_silently=True,
                    )
                except Exception:
                    pass
                created.append(username)
            except Exception as e:
                skipped.append(f"{email}: {str(e)}")

        return Response({
            "message": f"{len(created)} employees created, {len(skipped)} skipped.",
            "created": created,
            "skipped": skipped,
        }, status=status.HTTP_201_CREATED)


class PayrollCreateView(APIView):
    permission_classes = [IsHR]

    def post(self, request):
        serializer = PayrollSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Payroll created successfully", "payroll": serializer.data}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PayrollListView(generics.ListAPIView):
    permission_classes = [IsHR]
    queryset = Payroll.objects.select_related("employee").all().order_by("-created_at")
    serializer_class = PayrollSerializer


class MyPayrollsView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = PayrollSerializer

    def get_queryset(self):
        try:
            employee = Employee.objects.get(email=self.request.user.email)
            return Payroll.objects.filter(employee=employee).order_by("-created_at")
        except Employee.DoesNotExist:
            return Payroll.objects.none()


class PayrollDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            payroll = Payroll.objects.select_related("employee").get(pk=pk)
        except Payroll.DoesNotExist:
            return Response({"error": "Payroll not found"}, status=status.HTTP_404_NOT_FOUND)

        is_hr = hasattr(request.user, "profile") and request.user.profile.role == "HR"
        if not is_hr:
            try:
                employee = Employee.objects.get(email=request.user.email)
            except Employee.DoesNotExist:
                return Response({"error": "Not authorized"}, status=status.HTTP_403_FORBIDDEN)
            if payroll.employee != employee:
                return Response({"error": "You are not authorized to view this salary slip"}, status=status.HTTP_403_FORBIDDEN)

        return Response(PayrollSerializer(payroll).data)





class ChartStatsView(APIView):
    permission_classes = [IsHR]

    def get(self, request):
        start = request.query_params.get("start")
        end = request.query_params.get("end")

        # ── 1. EMPLOYEES (wave) – group by User.date_joined date ──
        emp_qs = User.objects.filter(profile__role="EMPLOYEE")
        if start:
            emp_qs = emp_qs.filter(date_joined__date__gte=start)
        if end:
            emp_qs = emp_qs.filter(date_joined__date__lte=end)
        emp_by_date = (
            emp_qs.annotate(day=TruncDate("date_joined"))
            .values("day")
            .annotate(count=Count("id"))
            .order_by("day")
        )
        employees_chart = [
            {"date": str(r["day"]), "employees": r["count"]} for r in emp_by_date
        ]

        # ── 2. ASSETS (pie) – group by status ──
        asset_qs = Asset.objects.all()
        if start:
            asset_qs = asset_qs.filter(date_joining__gte=start)
        if end:
            asset_qs = asset_qs.filter(date_joining__lte=end)
        asset_by_status = (
            asset_qs.values("status").annotate(count=Count("id"))
        )
        assets_chart = [
            {"name": r["status"], "value": r["count"]} for r in asset_by_status
        ]

        # ── 3. LEAVES (histogram) – group by leave_type ──
        leave_qs = LeaveRequest.objects.all()
        if start:
            leave_qs = leave_qs.filter(created_at__date__gte=start)
        if end:
            leave_qs = leave_qs.filter(created_at__date__lte=end)
        leave_by_type = (
            leave_qs.values("leave_type").annotate(count=Count("id"))
        )
        leaves_chart = [
            {"type": r["leave_type"], "count": r["count"]} for r in leave_by_type
        ]

        # ── 4. PAYROLLS (time series) – group by month+year ──
        payroll_qs = Payroll.objects.all()
        if start:
            payroll_qs = payroll_qs.filter(created_at__date__gte=start)
        if end:
            payroll_qs = payroll_qs.filter(created_at__date__lte=end)
        payroll_by_month = (
            payroll_qs.values("month", "year").annotate(count=Count("id")).order_by("year", "month")
        )
        MONTH_ORDER = ["January","February","March","April","May","June",
                       "July","August","September","October","November","December"]
        payrolls_chart = [
            {"period": f"{r['month'][:3]} {r['year']}", "payrolls": r["count"]}
            for r in sorted(payroll_by_month, key=lambda x: (x["year"], MONTH_ORDER.index(x["month"])))
        ]

        return Response({
            "employees": employees_chart,
            "assets": assets_chart,
            "leaves": leaves_chart,
            "payrolls": payrolls_chart,
        })


class ExportReportView(APIView):
    permission_classes = [IsHR]

    def get(self, request):
        start = request.query_params.get("start")
        end = request.query_params.get("end")
        sections = request.query_params.get("sections", "employees,leaves,payrolls,assets")
        sections = [s.strip() for s in sections.split(",")]

        data = {}

        if "employees" in sections:
            qs = Employee.objects.all()
            if start or end:
                emails = User.objects.all()
                if start:
                    emails = emails.filter(date_joined__date__gte=start)
                if end:
                    emails = emails.filter(date_joined__date__lte=end)
                qs = qs.filter(email__in=emails.values_list("email", flat=True))
            data["employees"] = list(qs.values(
                "id", "username", "email", "phone", "location",
                "gender", "dob", "position", "salary", "experience"
            ))

        if "leaves" in sections:
            qs = LeaveRequest.objects.select_related("employee").all()
            if start:
                qs = qs.filter(created_at__date__gte=start)
            if end:
                qs = qs.filter(created_at__date__lte=end)
            data["leaves"] = list(qs.values(
                "id", "employee__username", "employee__email",
                "leave_type", "from_date", "to_date", "reason", "status", "created_at"
            ))

        if "payrolls" in sections:
            qs = Payroll.objects.select_related("employee").all()
            if start:
                qs = qs.filter(created_at__date__gte=start)
            if end:
                qs = qs.filter(created_at__date__lte=end)
            data["payrolls"] = list(qs.values(
                "id", "employee__username", "employee__email",
                "basic_salary", "hra", "pf", "pt", "est", "insurance",
                "gross_salary", "total_deduction", "net_salary",
                "month", "year", "created_at"
            ))

        if "assets" in sections:
            qs = Asset.objects.select_related("employee").all()
            if start:
                qs = qs.filter(date_joining__gte=start)
            if end:
                qs = qs.filter(date_joining__lte=end)
            data["assets"] = list(qs.values(
                "id", "employee__username", "employee__email",
                "name", "type", "tracking_id", "date_joining", "status", "submitted_date"
            ))

        return Response(data)


class PayrollDownloadView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):

        payroll = Payroll.objects.select_related("employee").get(pk=pk)

        html_string = render_to_string(
            "salary_slip.html",
            {"payroll": payroll}
        )

        html = HTML(string=html_string)

        pdf_file = html.write_pdf()

        response = HttpResponse(
            pdf_file,
            content_type="application/pdf"
        )

        response["Content-Disposition"] = (
            f'attachment; filename="salary_slip.pdf"'
        )

        return response