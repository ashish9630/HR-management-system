from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.core.mail import send_mail
from django.conf import settings
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Employee, Asset, UserProfile, LeaveRequest, Payroll


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    confirm_password = serializers.CharField(write_only=True, min_length=6)
    role = serializers.ChoiceField(choices=["HR", "EMPLOYEE"], write_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "confirm_password", "role"]

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"password": "Password and Confirm Password do not match"})
        if User.objects.filter(email=attrs["email"]).exists():
            raise serializers.ValidationError({"email": "Email already exists"})
        if User.objects.filter(username=attrs["username"]).exists():
            raise serializers.ValidationError({"username": "Username already exists"})
        return attrs

    def create(self, validated_data):
        role = validated_data.pop("role")
        validated_data.pop("confirm_password", None)
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
        )
        UserProfile.objects.create(user=user, role=role)
        return user


class LoginSerializer(serializers.Serializer):
    username_or_email = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        username_or_email = attrs.get("username_or_email")
        password = attrs.get("password")
        username = username_or_email

        if "@" in username_or_email:
            try:
                user_obj = User.objects.get(email=username_or_email)
                username = user_obj.username
            except User.DoesNotExist:
                raise serializers.ValidationError("Invalid email or password")

        user = authenticate(username=username, password=password)
        if not user:
            raise serializers.ValidationError("Invalid username/email or password")

        role = "EMPLOYEE"
        if hasattr(user, "profile"):
            role = user.profile.role

        # employee record ka id nikalo agar EMPLOYEE hai
        employee_id = None
        if role == "EMPLOYEE":
            try:
                from .models import Employee
                emp = Employee.objects.get(email=user.email)
                employee_id = emp.id
            except Exception:
                pass

        refresh = RefreshToken.for_user(user)
        return {
            "user": {"id": user.id, "username": user.username, "email": user.email, "role": role, "employee_id": employee_id},
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }


class EmployeeSerializer(serializers.ModelSerializer):
    age = serializers.ReadOnlyField()
    password = serializers.CharField(write_only=True, min_length=6, required=True)

    class Meta:
        model = Employee
        fields = [
            "id", "username", "email", "password", "phone", "location", "gender",
            "dob", "age", "aadhar", "position", "salary", "experience",
        ]

    def get_fields(self):
        fields = super().get_fields()
        if self.instance is not None:
            fields["password"].required = False
        return fields

    def validate_email(self, value):
        # on create: check both Employee and User email uniqueness
        instance = self.instance
        if instance is None:
            if Employee.objects.filter(email=value).exists():
                raise serializers.ValidationError("Employee with this email already exists.")
            if User.objects.filter(email=value).exists():
                raise serializers.ValidationError("User with this email already exists.")
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        # create Django User + UserProfile
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=password,
        )
        UserProfile.objects.create(user=user, role="EMPLOYEE")
        employee = Employee.objects.create(**validated_data)

        # Send welcome email to employee
        try:
            send_mail(
                subject="Your Account Has Been Created",
                message=(
                    f"Hello {validated_data['username']},\n\n"
                    f"Your account has been created by HR.\n\n"
                    f"Email    : {validated_data['email']}\n"
                    f"Password : {password}\n\n"
                    f"Login here: http://localhost:5173/login\n\n"
                    f"Please keep your credentials safe."
                ),
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[validated_data["email"]],
                fail_silently=False,
            )
        except Exception:
            pass  # email fail hone pe employee creation rok nahi

        return employee

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        # sync username/email to Django User if exists
        try:
            user = User.objects.get(email=instance.email)
            user.username = validated_data.get("username", instance.username)
            user.email = validated_data.get("email", instance.email)
            if password:
                user.set_password(password)
            user.save()
        except User.DoesNotExist:
            pass
        return super().update(instance, validated_data)


class AssetSerializer(serializers.ModelSerializer):
    employee_username = serializers.CharField(source="employee.username", read_only=True)
    employee_email = serializers.CharField(source="employee.email", read_only=True)

    class Meta:
        model = Asset
        fields = [
            "id", "employee", "employee_username", "employee_email",
            "name", "type", "tracking_id", "date_joining", "status", "submitted_date",
        ]
        read_only_fields = ["submitted_date"]


class AssetStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asset
        fields = ["status", "submitted_date"]
        read_only_fields = ["submitted_date"]


class LeaveRequestSerializer(serializers.ModelSerializer):
    employee_username = serializers.CharField(source="employee.username", read_only=True)
    employee_email = serializers.CharField(source="employee.email", read_only=True)

    class Meta:
        model = LeaveRequest
        fields = [
            "id", "employee", "employee_username", "employee_email",
            "leave_type", "from_date", "to_date", "reason", "status", "created_at",
        ]
        read_only_fields = ["status", "created_at"]


class PayrollSerializer(serializers.ModelSerializer):
    employee_username = serializers.CharField(source="employee.username", read_only=True)
    employee_email = serializers.CharField(source="employee.email", read_only=True)
    employee_position = serializers.CharField(source="employee.position", read_only=True)

    class Meta:
        model = Payroll
        fields = [
            "id", "employee", "employee_username", "employee_email", "employee_position",
            "basic_salary", "hra", "pf", "pt", "est", "insurance",
            "gross_salary", "total_deduction", "net_salary",
            "month", "year", "created_at",
        ]
        read_only_fields = ["gross_salary", "total_deduction", "net_salary", "created_at"]
