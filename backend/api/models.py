from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import date


class UserProfile(models.Model):
    ROLE_CHOICES = (("HR", "HR"), ("EMPLOYEE", "EMPLOYEE"))
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="EMPLOYEE")

    def __str__(self):
        return f"{self.user.username} - {self.role}"


class Employee(models.Model):
    GENDER_CHOICES = (("Male", "Male"), ("Female", "Female"), ("Other", "Other"))

    username = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    location = models.CharField(max_length=200, blank=True, null=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True, null=True)
    dob = models.DateField(blank=True, null=True)
    aadhar = models.CharField(max_length=12, blank=True, null=True)
    position = models.CharField(max_length=100, blank=True, null=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    experience = models.CharField(max_length=50, blank=True, null=True)

    @property
    def age(self):
        if self.dob:
            today = date.today()
            return today.year - self.dob.year - ((today.month, today.day) < (self.dob.month, self.dob.day))
        return None

    def __str__(self):
        return self.username


class Asset(models.Model):
    STATUS_CHOICES = (
        ("Submitted", "Submitted"),
        ("Using", "Using"),
        ("Repair", "Repair"),
    )

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="assets")
    name = models.CharField(max_length=150)
    type = models.CharField(max_length=100)
    tracking_id = models.CharField(max_length=100, unique=True)
    date_joining = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Using")
    submitted_date = models.DateField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if self.status == "Submitted":
            self.submitted_date = timezone.localdate()
        else:
            self.submitted_date = None
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.employee.username}"


class LeaveRequest(models.Model):
    LEAVE_TYPE_CHOICES = (
        ("Sick Leave", "Sick Leave"),
        ("Casual Leave", "Casual Leave"),
        ("Half Leave", "Half Leave"),
        ("Maternity Leave", "Maternity Leave"),
        ("Paternity Leave", "Paternity Leave"),
    )
    STATUS_CHOICES = (
        ("Pending", "Pending"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    )

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="leaves")
    leave_type = models.CharField(max_length=50, choices=LEAVE_TYPE_CHOICES)
    from_date = models.DateField()
    to_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee.username} - {self.leave_type} ({self.status})"


class Payroll(models.Model):
    MONTH_CHOICES = [
        ("January", "January"), ("February", "February"), ("March", "March"),
        ("April", "April"), ("May", "May"), ("June", "June"),
        ("July", "July"), ("August", "August"), ("September", "September"),
        ("October", "October"), ("November", "November"), ("December", "December"),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="payrolls")
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2)
    hra = models.DecimalField(max_digits=10, decimal_places=2)
    pf = models.DecimalField(max_digits=10, decimal_places=2)
    pt = models.DecimalField(max_digits=10, decimal_places=2)
    est = models.DecimalField(max_digits=10, decimal_places=2)
    insurance = models.DecimalField(max_digits=10, decimal_places=2)
    gross_salary = models.DecimalField(max_digits=10, decimal_places=2, editable=False)
    total_deduction = models.DecimalField(max_digits=10, decimal_places=2, editable=False)
    net_salary = models.DecimalField(max_digits=10, decimal_places=2, editable=False)
    month = models.CharField(max_length=20, choices=MONTH_CHOICES)
    year = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.gross_salary = self.basic_salary + self.hra
        self.total_deduction = self.pf + self.pt + self.est + self.insurance
        self.net_salary = self.gross_salary - self.total_deduction
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.employee.username} - {self.month} {self.year}"
