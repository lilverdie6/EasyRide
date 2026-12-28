from datetime import time, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from bookings.models import Route, Trip


class Command(BaseCommand):
    help = 'Create sample EasyRide routes and trips.'

    def handle(self, *args, **options):
        route_specs = [
            ('Lilongwe', 'Blantyre', 'EasyRide Express', '08:30', '14:15', 25000),
            ('Lilongwe', 'Mzuzu', 'Northern Star', '07:15', '15:45', 35000),
            ('Blantyre', 'Zomba', 'Southern Shuttle', '09:00', '11:00', 12000),
            ('Lilongwe', 'Dedza', 'Central Connector', '10:30', '13:00', 10000),
            ('Blantyre', 'Lilongwe', 'EasyRide Express', '14:00', '19:45', 25000),
            ('Mzuzu', 'Karonga', 'Lakeview Coach', '08:00', '12:30', 18000),
            ('Lilongwe', 'Salima', 'Central Connector', '11:00', '14:00', 12000),
        ]

        created_routes = 0
        created_trips = 0
        for index, (origin, destination, bus, departure, arrival, price) in enumerate(route_specs):
            route, created = Route.objects.get_or_create(
                origin=origin,
                destination=destination,
            )
            created_routes += created
            departure_hour, departure_minute = map(int, departure.split(':'))
            arrival_hour, arrival_minute = map(int, arrival.split(':'))
            trip, created = Trip.objects.get_or_create(
                route=route,
                bus_name=bus,
                departure_date=timezone.localdate() + timedelta(days=(index % 7) + 1),
                defaults={
                    'departure_time': time(departure_hour, departure_minute),
                    'arrival_time': time(arrival_hour, arrival_minute),
                    'price': price,
                    'total_seats': 40,
                },
            )
            created_trips += created

        self.stdout.write(self.style.SUCCESS(
            f'Seeded {created_routes} routes and {created_trips} trips.'
        ))
