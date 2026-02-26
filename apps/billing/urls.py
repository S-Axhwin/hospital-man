from django.urls import path
from . import views

urlpatterns = [
    path('invoices/',             views.InvoiceListView.as_view(),   name='invoice_list'),
    path('invoices/create/',      views.InvoiceCreateView.as_view(), name='invoice_create'),
    path('invoices/<int:pk>/',    views.InvoiceDetailView.as_view(), name='invoice_detail'),
    path('invoices/<int:pk>/pay/', views.RecordPaymentView.as_view(), name='record_payment'),
]
