from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('trips/<int:pk>/', views.trip_detail, name='trip_detail'),
    path('booking/<uuid:reference>/', views.booking_confirmed, name='booking_confirmed'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('bookings/<int:pk>/cancel/', views.cancel_booking, name='cancel_booking'),
]
