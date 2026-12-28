from datetime import date, time, timedelta

from django.core.management.base import BaseCommand

from bookings.models import Route, Trip


class Command(BaseCommand):
    help = 'Create sample EasyRide routes and trips.'

    def handle(self, *args, **options):
        route_specs = [
            ('Accra', 'Kumasi', 'EasyLine 101', '08:30', '13:15', 85),
            ('Accra', 'Takoradi', 'Coastal Express', '09:00', '14:30', 95),
            ('Kumasi', 'Tamale', 'Northern Star', '07:15', '15:45', 110),
            ('Accra', 'Cape Coast', 'Palm City Bus', '10:30', '13:00', 45),
            ('Kumasi', 'Accra', 'EasyLine 202', '14:00', '18:45', 85),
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
                departure_date=date.today() + timedelta(days=(index % 7) + 1),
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
