from django.urls import path
from . import views

urlpatterns = [
    path('',             views.PatientListView.as_view(),   name='patient_list'),
    path('create/',      views.PatientCreateView.as_view(), name='patient_create'),
    path('me/',          views.MyPatientProfileView.as_view(), name='my_patient_profile'),
    path('<int:pk>/',    views.PatientDetailView.as_view(), name='patient_detail'),
]
