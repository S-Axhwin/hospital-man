from django.db import models
from apps.appointments.models import Appointment


class Invoice(models.Model):
    PAYMENT_STATUS = [
        ('unpaid',    'Unpaid'),
        ('paid',      'Paid'),
        ('partial',   'Partially Paid'),
        ('refunded',  'Refunded'),
        ('cancelled', 'Cancelled'),
    ]

    PAYMENT_METHOD = [
        ('cash',   'Cash'),
        ('card',   'Card'),
        ('upi',    'UPI'),
        ('online', 'Online Transfer'),
        ('insurance', 'Insurance'),
    ]

    appointment       = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='invoice')
    invoice_number    = models.CharField(max_length=20, unique=True, blank=True)
    consultation_fee  = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    additional_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    discount          = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    tax               = models.DecimalField(max_digits=5, decimal_places=2, default=0.00, help_text='Tax percentage')
    total_amount      = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    amount_paid       = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    payment_status    = models.CharField(max_length=10, choices=PAYMENT_STATUS, default='unpaid')
    payment_method    = models.CharField(max_length=15, choices=PAYMENT_METHOD, blank=True)
    notes             = models.TextField(blank=True)
    issued_at         = models.DateTimeField(auto_now_add=True)
    paid_at           = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'invoices'
        ordering = ['-issued_at']

    def __str__(self):
        return f"Invoice #{self.invoice_number} — {self.appointment.patient}"

    def save(self, *args, **kwargs):
        # Auto-generate invoice number
        if not self.invoice_number:
            last = Invoice.objects.order_by('-id').first()
            num  = (last.id + 1) if last else 1
            self.invoice_number = f"INV-{num:06d}"

        # Auto-calculate total
        subtotal     = self.consultation_fee + self.additional_charges
        tax_amount   = subtotal * (self.tax / 100)
        self.total_amount = subtotal + tax_amount - self.discount

        # Auto-set payment status
        if self.amount_paid >= self.total_amount:
            self.payment_status = 'paid'
        elif self.amount_paid > 0:
            self.payment_status = 'partial'

        super().save(*args, **kwargs)

    @property
    def balance_due(self):
        return self.total_amount - self.amount_paid
