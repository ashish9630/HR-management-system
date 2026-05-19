from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    RegisterView,
    LoginView,
    EmployeeListCreateView,
    EmployeeDetailView,
    AssetListView,
    AddAssetForEmployeeView,
    AssetsByEmployeeView,
    AssetDetailView,
    AssetStatusUpdateView,
)

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    path("employees/", EmployeeListCreateView.as_view(), name="employee-list-create"),
    path("employees/<int:pk>/", EmployeeDetailView.as_view(), name="employee-detail"),

    path("assets/", AssetListView.as_view(), name="asset-list"),
    path("assets/<int:pk>/", AssetDetailView.as_view(), name="asset-detail"),

    path(
        "employees/<int:employee_id>/assets/add/",
        AddAssetForEmployeeView.as_view(),
        name="add-asset-for-employee"
    ),

    path(
        "employees/<int:employee_id>/assets/",
        AssetsByEmployeeView.as_view(),
        name="assets-by-employee"
    ),

    path(
        "assets/<int:pk>/status/",
        AssetStatusUpdateView.as_view(),
        name="asset-status-update"
    ),
]