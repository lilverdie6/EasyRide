from datetime import time, timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Booking, Route, Trip
from .validators import normalize_malawi_phone


class EasyRideTests(TestCase):
    def setUp(self):
        self.route = Route.objects.create(origin='Lilongwe', destination='Blantyre')
        self.trip = Trip.objects.create(
            route=self.route,
            bus_name='EasyLine 101',
            departure_date=timezone.localdate() + timedelta(days=3),
            departure_time=time(8, 30),
            arrival_time=time(13, 15),
            price='25000.00',
            total_seats=40,
        )

    def test_home_lists_upcoming_trip(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Lilongwe')
        self.assertContains(response, 'Blantyre')
        self.assertContains(response, 'MWK 25,000')
        self.assertContains(response, 'Northern Region')
        self.assertContains(response, 'Nkhata Bay')

    def test_booking_is_created_and_confirmed(self):
        response = self.client.post(reverse('trip_detail', args=[self.trip.pk]), {
            'passenger_name': 'Ama Mensah',
            'passenger_phone': '0991 234 567',
            'passenger_email': 'ama@example.com',
            'seats': '2',
        })
        booking = Booking.objects.get(passenger_name='Ama Mensah')
        self.assertRedirects(
            response,
            reverse('booking_confirmed', args=[booking.reference]),
        )
        self.assertEqual(self.trip.available_seats, 38)
        self.assertEqual(booking.passenger_phone, '+265991234567')

    def test_booking_cannot_exceed_available_seats(self):
        response = self.client.post(reverse('trip_detail', args=[self.trip.pk]), {
            'passenger_name': 'Kwame',
            'passenger_phone': '0991 234 567',
            'passenger_email': 'kwame@example.com',
            'seats': '41',
        })
        self.assertContains(response, 'Only 40 seat')
        self.assertFalse(Booking.objects.exists())

    def test_cancel_booking_releases_seat(self):
        booking = Booking.objects.create(
            trip=self.trip,
            passenger_name='Kojo',
            passenger_phone='+265 991 234 567',
            passenger_email='kojo@example.com',
            seats=3,
        )
        self.assertEqual(self.trip.available_seats, 37)
        response = self.client.post(reverse('cancel_booking', args=[booking.pk]))
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.STATUS_CANCELLED)
        self.assertEqual(self.trip.available_seats, 40)
        self.assertRedirects(response, reverse('my_bookings'))

    def test_malawi_phone_lookup_normalizes_local_and_country_code(self):
        booking = Booking.objects.create(
            trip=self.trip,
            passenger_name='Tadala',
            passenger_phone=normalize_malawi_phone('0991 234 567'),
            passenger_email='tadala@example.com',
        )
        response = self.client.get(reverse('my_bookings'), {'phone': '+265 991 234 567'})
        self.assertContains(response, booking.reference.hex.upper())

    def test_invalid_phone_is_rejected(self):
        self.assertIsNone(normalize_malawi_phone('12345'))
        response = self.client.post(reverse('trip_detail', args=[self.trip.pk]), {
            'passenger_name': 'Tadala',
            'passenger_phone': '12345',
            'passenger_email': 'tadala@example.com',
            'seats': '1',
        })
        self.assertContains(response, 'valid Malawi phone number')
        self.assertFalse(Booking.objects.exists())

    def test_routes_reject_non_malawi_districts(self):
        route = Route(origin='Accra', destination='Blantyre')
        with self.assertRaises(ValidationError):
            route.full_clean()
        district_count = sum(len(options) for _, options in Route.DISTRICT_CHOICES)
        self.assertEqual(district_count, 28)
