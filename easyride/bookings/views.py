from datetime import date

from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .models import Booking, Route, Trip


def home(request):
    routes = Route.objects.all()
    origin = request.GET.get('origin', '').strip()
    destination = request.GET.get('destination', '').strip()
    travel_date = request.GET.get('date', '').strip()
    trips = Trip.objects.filter(departure_date__gte=date.today())

    if origin:
        trips = trips.filter(route__origin__icontains=origin)
    if destination:
        trips = trips.filter(route__destination__icontains=destination)
    if travel_date:
        try:
            parsed_date = date.fromisoformat(travel_date)
            trips = trips.filter(departure_date=parsed_date)
        except ValueError:
            messages.error(request, 'Please enter a valid travel date.')

    return render(request, 'bookings/home.html', {
        'routes': routes,
        'trips': trips.select_related('route')[:20],
        'origin': origin,
        'destination': destination,
        'travel_date': travel_date,
    })


def trip_detail(request, pk):
    trip = get_object_or_404(Trip.objects.select_related('route'), pk=pk)
    if request.method == 'POST':
        passenger_name = request.POST.get('passenger_name', '').strip()
        passenger_phone = request.POST.get('passenger_phone', '').strip()
        passenger_email = request.POST.get('passenger_email', '').strip()
        try:
            seats = int(request.POST.get('seats', '1'))
        except (TypeError, ValueError):
            seats = 0

        if not passenger_name or not passenger_phone or not passenger_email:
            messages.error(request, 'Please complete all passenger fields.')
        elif seats < 1:
            messages.error(request, 'Please select at least one seat.')
        elif seats > trip.available_seats:
            messages.error(request, f'Only {trip.available_seats} seat(s) remain.')
        else:
            with transaction.atomic():
                trip = Trip.objects.select_for_update().select_related('route').get(pk=pk)
                if seats > trip.available_seats:
                    messages.error(request, f'Only {trip.available_seats} seat(s) remain.')
                else:
                    booking = Booking.objects.create(
                        trip=trip,
                        passenger_name=passenger_name,
                        passenger_phone=passenger_phone,
                        passenger_email=passenger_email,
                        seats=seats,
                    )
                    return redirect('booking_confirmed', reference=booking.reference)

    return render(request, 'bookings/trip_detail.html', {'trip': trip})


def booking_confirmed(request, reference):
    booking = get_object_or_404(
        Booking.objects.select_related('trip__route'),
        reference=reference,
    )
    return render(request, 'bookings/confirmed.html', {'booking': booking})


def my_bookings(request):
    phone = request.GET.get('phone', '').strip()
    bookings = Booking.objects.none()
    if phone:
        bookings = Booking.objects.filter(
            Q(passenger_phone__icontains=phone)
        ).select_related('trip__route')
    return render(request, 'bookings/my_bookings.html', {
        'phone': phone,
        'bookings': bookings,
    })


def cancel_booking(request, pk):
    if request.method != 'POST':
        return redirect('my_bookings')
    booking = get_object_or_404(Booking, pk=pk)
    if booking.status != Booking.STATUS_CANCELLED:
        booking.status = Booking.STATUS_CANCELLED
        booking.save(update_fields=['status'])
        messages.success(request, 'Booking cancelled successfully.')
    return redirect('my_bookings')
