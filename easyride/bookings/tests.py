from datetime import date, time, timedelta

from django.test import TestCase
from django.urls import reverse

from .models import Booking, Route, Trip


class EasyRideTests(TestCase):
    def setUp(self):
        self.route = Route.objects.create(origin='Accra', destination='Kumasi')
        self.trip = Trip.objects.create(
            route=self.route,
            bus_name='EasyLine 101',
            departure_date=date.today() + timedelta(days=3),
            departure_time=time(8, 30),
            arrival_time=time(13, 15),
            price='85.00',
            total_seats=40,
        )

    def test_home_lists_upcoming_trip(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Accra')
        self.assertContains(response, 'Kumasi')

    def test_booking_is_created_and_confirmed(self):
        response = self.client.post(reverse('trip_detail', args=[self.trip.pk]), {
            'passenger_name': 'Ama Mensah',
            'passenger_phone': '0240000000',
            'passenger_email': 'ama@example.com',
            'seats': '2',
        })
        booking = Booking.objects.get(passenger_name='Ama Mensah')
        self.assertRedirects(
            response,
            reverse('booking_confirmed', args=[booking.reference]),
        )
        self.assertEqual(self.trip.available_seats, 38)

    def test_booking_cannot_exceed_available_seats(self):
        response = self.client.post(reverse('trip_detail', args=[self.trip.pk]), {
            'passenger_name': 'Kwame',
            'passenger_phone': '0241111111',
            'passenger_email': 'kwame@example.com',
            'seats': '41',
        })
        self.assertContains(response, 'Only 40 seat')
        self.assertFalse(Booking.objects.exists())

    def test_cancel_booking_releases_seat(self):
        booking = Booking.objects.create(
            trip=self.trip,
            passenger_name='Kojo',
            passenger_phone='0242222222',
            passenger_email='kojo@example.com',
            seats=3,
        )
        self.assertEqual(self.trip.available_seats, 37)
        response = self.client.post(reverse('cancel_booking', args=[booking.pk]))
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.STATUS_CANCELLED)
        self.assertEqual(self.trip.available_seats, 40)
        self.assertRedirects(response, reverse('my_bookings'))
