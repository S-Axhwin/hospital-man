from rest_framework import serializers
from apps.appointments.serializers import AppointmentSerializer
from .models import Invoice


class InvoiceSerializer(serializers.ModelSerializer):
    appointment     = AppointmentSerializer(read_only=True)
    balance_due     = serializers.DecimalField(read_only=True, max_digits=10, decimal_places=2)
    status_display  = serializers.CharField(source='get_payment_status_display', read_only=True)
    method_display  = serializers.CharField(source='get_payment_method_display', read_only=True)

    class Meta:
        model  = Invoice
        fields = [
            'id', 'invoice_number', 'appointment',
            'consultation_fee', 'additional_charges', 'discount',
            'tax', 'total_amount', 'amount_paid', 'balance_due',
            'payment_status', 'status_display',
            'payment_method', 'method_display',
            'notes', 'issued_at', 'paid_at',
        ]


class InvoiceCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Invoice
        fields = [
            'appointment', 'consultation_fee', 'additional_charges',
            'discount', 'tax', 'notes',
        ]

    def validate_appointment(self, appointment):
        if hasattr(appointment, 'invoice'):
            raise serializers.ValidationError('An invoice already exists for this appointment.')
        return appointment


class InvoicePaymentSerializer(serializers.ModelSerializer):
    """Used to record a payment against an invoice."""
    class Meta:
        model  = Invoice
        fields = ['amount_paid', 'payment_method', 'paid_at']

    def validate_amount_paid(self, value):
        if value <= 0:
            raise serializers.ValidationError('Payment amount must be greater than zero.')
        return value
