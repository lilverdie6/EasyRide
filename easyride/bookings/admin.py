from django.contrib import admin

from .models import Booking, Route, Trip


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('origin', 'destination')


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ('route', 'bus_name', 'departure_date', 'departure_time', 'price', 'available_seats')
    list_filter = ('departure_date', 'route')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('reference', 'passenger_name', 'trip', 'seats', 'status', 'created_at')
    list_filter = ('status', 'trip')

# Register your models here.
