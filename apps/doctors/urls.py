from django.urls import path
from . import views

urlpatterns = [
    # Doctor list & create
    path('',              views.DoctorListView.as_view(),   name='doctor_list'),
    path('create/',       views.DoctorCreateView.as_view(), name='doctor_create'),
    path('me/',           views.MyDoctorProfileView.as_view(), name='my_doctor_profile'),

    # Doctor detail
    path('<int:pk>/',     views.DoctorDetailView.as_view(), name='doctor_detail'),

    # Schedules
    path('<int:pk>/schedule/',         views.DoctorScheduleView.as_view(),       name='doctor_schedule'),
    path('schedule/<int:pk>/',         views.DoctorScheduleDetailView.as_view(), name='schedule_detail'),

    # Specializations
    path('specializations/',           views.SpecializationListCreateView.as_view(), name='specialization_list'),
    path('specializations/<int:pk>/',  views.SpecializationDetailView.as_view(),     name='specialization_detail'),
]
