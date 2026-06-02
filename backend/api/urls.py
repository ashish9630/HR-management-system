from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    RegisterView,
    LoginView,
    MeView,
    EmployeeListCreateView,
    EmployeeDetailView,
    AssetListView,
    AddAssetForEmployeeView,
    AssetsByEmployeeView,
    AssetDetailView,
    AssetStatusUpdateView,
    LeaveRequestCreateView,
    LeaveRequestListView,
    LeaveStatusUpdateView,
    BulkUploadView,
    PayrollCreateView,
    PayrollListView,
    MyPayrollsView,
    PayrollDetailView,
    PayrollDownloadView,
    ExportReportView,
    ChartStatsView,
)

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/me/", MeView.as_view(), name="me"),

    path("employees/", EmployeeListCreateView.as_view(), name="employee-list-create"),
    path("employees/<int:pk>/", EmployeeDetailView.as_view(), name="employee-detail"),

    path("assets/", AssetListView.as_view(), name="asset-list"),
    path("assets/<int:pk>/", AssetDetailView.as_view(), name="asset-detail"),

    path("employees/<int:employee_id>/assets/add/",AddAssetForEmployeeView.as_view(),name="add-asset-for-employee"),

    path("employees/<int:employee_id>/assets/",AssetsByEmployeeView.as_view(),name="assets-by-employee"),

    path("assets/<int:pk>/status/",AssetStatusUpdateView.as_view(),name="asset-status-update"),

    path("leaves/", LeaveRequestCreateView.as_view(), name="leave-request"),
    path("leaves/all/", LeaveRequestListView.as_view(), name="leave-list"),
    path("leaves/<int:pk>/status/", LeaveStatusUpdateView.as_view(), name="leave-status-update"),
    path("employees/bulk-upload/", BulkUploadView.as_view(), name="bulk-upload"),

    path("payrolls/create/", PayrollCreateView.as_view(), name="payroll-create"),
    path("payrolls/", PayrollListView.as_view(), name="payroll-list"),
    path("payrolls/<int:pk>/", PayrollDetailView.as_view(), name="payroll-detail"),
    path("payrolls/<int:pk>/download/", PayrollDownloadView.as_view(), name="payroll-download"),
    path("my-payrolls/", MyPayrollsView.as_view(), name="my-payrolls"),
    path("export-report/", ExportReportView.as_view(), name="export-report"),
    path("chart-stats/", ChartStatsView.as_view(), name="chart-stats"),
]