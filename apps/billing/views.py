from rest_framework import generics, permissions
from apps.accounts.permissions import IsAdmin, IsPatient
from .models import Invoice
from .serializers import InvoiceSerializer, InvoiceCreateSerializer, InvoicePaymentSerializer


class InvoiceListView(generics.ListAPIView):
    """
    GET /api/billing/invoices/
    - Admin: all invoices
    - Patient: their own invoices
    Filter: ?status=unpaid&patient=<id>
    """
    serializer_class   = InvoiceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs   = Invoice.objects.select_related(
            'appointment__doctor__user',
            'appointment__patient__user',
        )

        if user.is_patient:
            qs = qs.filter(appointment__patient=user.patient_profile)

        status = self.request.query_params.get('status')
        if status:
            qs = qs.filter(payment_status=status)

        return qs


class InvoiceCreateView(generics.CreateAPIView):
    """POST /api/billing/invoices/ → Admin creates an invoice."""
    serializer_class   = InvoiceCreateSerializer
    permission_classes = [IsAdmin]


class InvoiceDetailView(generics.RetrieveUpdateAPIView):
    """
    GET  /api/billing/invoices/<pk>/
    PUT  /api/billing/invoices/<pk>/  → admin only
    """
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs   = Invoice.objects.select_related(
            'appointment__doctor__user',
            'appointment__patient__user',
        )
        if user.is_patient:
            return qs.filter(appointment__patient=user.patient_profile)
        return qs

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return InvoiceCreateSerializer
        return InvoiceSerializer

    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH'):
            return [IsAdmin()]
        return [permissions.IsAuthenticated()]


class RecordPaymentView(generics.UpdateAPIView):
    """
    PATCH /api/billing/invoices/<pk>/pay/
    Admin records a payment for an invoice.
    """
    serializer_class   = InvoicePaymentSerializer
    permission_classes = [IsAdmin]
    queryset           = Invoice.objects.all()
    http_method_names  = ['patch']
