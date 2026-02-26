from django.urls import path
from . import views

urlpatterns = [
    path('',          views.PrescriptionListView.as_view(),   name='prescription_list'),
    path('create/',   views.PrescriptionCreateView.as_view(), name='prescription_create'),
    path('<int:pk>/', views.PrescriptionDetailView.as_view(), name='prescription_detail'),
]
