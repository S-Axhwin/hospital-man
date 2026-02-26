from django.contrib import admin
from .models import Invoice


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display  = ['invoice_number', 'appointment', 'total_amount', 'amount_paid', 'payment_status', 'issued_at']
    list_filter   = ['payment_status', 'payment_method']
    search_fields = ['invoice_number', 'appointment__patient__user__first_name']
    readonly_fields = ['invoice_number', 'total_amount', 'issued_at']
