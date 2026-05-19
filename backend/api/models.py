from django.db import models
from django.utils import timezone


class Employee(models.Model):
    username = models.CharField(max_length=150)
    email = models.EmailField(unique=True)

    def __str__(self):
        return self.username


class Asset(models.Model):
    STATUS_CHOICES = (
        ("Submitted", "Submitted"),
        ("Using", "Using"),
        ("Repair", "Repair"),
    )

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name="assets"
    )
    name = models.CharField(max_length=150)
    type = models.CharField(max_length=100)
    tracking_id = models.CharField(max_length=100, unique=True)
    date_joining = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Using"
    )
    submitted_date = models.DateField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if self.status == "Submitted":
            self.submitted_date = timezone.localdate()
        else:
            self.submitted_date = None

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.employee.username}"