from django.urls import path
from . import views

urlpatterns = [
    path('',                             views.AppointmentListView.as_view(),          name='appointment_list'),
    path('create/',                      views.AppointmentCreateView.as_view(),        name='appointment_create'),
    path('book/',                        views.PatientBookAppointmentView.as_view(),   name='book_appointment'),
    path('<int:pk>/',                    views.AppointmentDetailView.as_view(),        name='appointment_detail'),
    path('<int:pk>/status/',             views.AppointmentStatusUpdateView.as_view(),  name='appointment_status'),
    path('<int:pk>/cancel/',             views.CancelAppointmentView.as_view(),        name='cancel_appointment'),
    path('doctor/<int:pk>/by-date/',     views.DoctorAppointmentsByDateView.as_view(), name='doctor_appointments_by_date'),
]
