from django.db import models
from apps.accounts.models import User


class Specialization(models.Model):
    name        = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Doctor(models.Model):
    user             = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile')
    specialization   = models.ForeignKey(Specialization, on_delete=models.SET_NULL, null=True, related_name='doctors')
    license_number   = models.CharField(max_length=50, unique=True)
    bio              = models.TextField(blank=True)
    years_experience = models.PositiveIntegerField(default=0)
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_available     = models.BooleanField(default=True)
    created_at       = models.DateTimeField(auto_now_add=True)
    updated_at       = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Dr. {self.user.get_full_name()} — {self.specialization}"

    class Meta:
        db_table = 'doctors'
        ordering = ['user__first_name']


class DoctorSchedule(models.Model):
    """Working hours per day for each doctor."""
    DAYS = [
        (0, 'Monday'), (1, 'Tuesday'), (2, 'Wednesday'),
        (3, 'Thursday'), (4, 'Friday'), (5, 'Saturday'), (6, 'Sunday'),
    ]

    doctor     = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='schedules')
    day        = models.IntegerField(choices=DAYS)
    start_time = models.TimeField()
    end_time   = models.TimeField()
    is_active  = models.BooleanField(default=True)

    class Meta:
        db_table = 'doctor_schedules'
        unique_together = ['doctor', 'day']
        ordering = ['day']

    def __str__(self):
        return f"{self.doctor} — {self.get_day_display()} ({self.start_time}–{self.end_time})"
