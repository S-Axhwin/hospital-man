from django.db import models
from apps.doctors.models import Doctor
from apps.patients.models import Patient


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending',    'Pending'),
        ('confirmed',  'Confirmed'),
        ('completed',  'Completed'),
        ('cancelled',  'Cancelled'),
        ('no_show',    'No Show'),
    ]

    doctor       = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    patient      = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    date         = models.DateField()
    start_time   = models.TimeField()
    end_time     = models.TimeField()
    status       = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    reason       = models.TextField(help_text='Reason for the visit')
    notes        = models.TextField(blank=True, help_text='Doctor notes')
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'appointments'
        ordering = ['-date', '-start_time']

    def __str__(self):
        return f"{self.patient} → Dr.{self.doctor.user.last_name} on {self.date} at {self.start_time}"

    def clean(self):
        from django.core.exceptions import ValidationError
        # Prevent double-booking for the same doctor at the same time slot
        overlapping = Appointment.objects.filter(
            doctor=self.doctor,
            date=self.date,
            status__in=['pending', 'confirmed'],
        ).exclude(pk=self.pk)

        for appt in overlapping:
            if not (self.end_time <= appt.start_time or self.start_time >= appt.end_time):
                raise ValidationError('Doctor already has an appointment in this time slot.')
