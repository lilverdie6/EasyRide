import uuid

from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse


MALAWI_DISTRICTS = (
    ('Northern Region', (
        ('Chitipa', 'Chitipa'),
        ('Karonga', 'Karonga'),
        ('Likoma', 'Likoma'),
        ('Mzimba', 'Mzimba'),
        ('Nkhata Bay', 'Nkhata Bay'),
        ('Rumphi', 'Rumphi'),
    )),
    ('Central Region', (
        ('Dedza', 'Dedza'),
        ('Dowa', 'Dowa'),
        ('Kasungu', 'Kasungu'),
        ('Lilongwe', 'Lilongwe'),
        ('Mchinji', 'Mchinji'),
        ('Nkhotakota', 'Nkhotakota'),
        ('Ntcheu', 'Ntcheu'),
        ('Ntchisi', 'Ntchisi'),
        ('Salima', 'Salima'),
    )),
    ('Southern Region', (
        ('Balaka', 'Balaka'),
        ('Blantyre', 'Blantyre'),
        ('Chikwawa', 'Chikwawa'),
        ('Chiradzulu', 'Chiradzulu'),
        ('Machinga', 'Machinga'),
        ('Mangochi', 'Mangochi'),
        ('Mulanje', 'Mulanje'),
        ('Mwanza', 'Mwanza'),
        ('Neno', 'Neno'),
        ('Nsanje', 'Nsanje'),
        ('Phalombe', 'Phalombe'),
        ('Thyolo', 'Thyolo'),
        ('Zomba', 'Zomba'),
    )),
)


class Route(models.Model):
    DISTRICT_CHOICES = MALAWI_DISTRICTS

    origin = models.CharField(max_length=100, choices=DISTRICT_CHOICES)
    destination = models.CharField(max_length=100, choices=DISTRICT_CHOICES)

    class Meta:
        unique_together = ('origin', 'destination')
        ordering = ('origin', 'destination')

    def __str__(self):
        return f'{self.origin} to {self.destination}'


class Trip(models.Model):
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='trips')
    bus_name = models.CharField(max_length=100)
    departure_date = models.DateField()
    departure_time = models.TimeField()
    arrival_time = models.TimeField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    total_seats = models.PositiveIntegerField(default=40)

    class Meta:
        ordering = ('departure_date', 'departure_time')

    def __str__(self):
        return f'{self.route} — {self.bus_name}'

    @property
    def available_seats(self):
        reserved = sum(
            booking.seats
            for booking in self.bookings.filter(status='confirmed')
        )
        return max(0, self.total_seats - reserved)

    def get_absolute_url(self):
        return reverse('trip_detail', args=[self.pk])


class Booking(models.Model):
    STATUS_CONFIRMED = 'confirmed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_CHOICES = (
        (STATUS_CONFIRMED, 'Confirmed'),
        (STATUS_CANCELLED, 'Cancelled'),
    )

    reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    trip = models.ForeignKey(Trip, on_delete=models.PROTECT, related_name='bookings')
    passenger_name = models.CharField(max_length=120)
    passenger_phone = models.CharField(max_length=30)
    passenger_email = models.EmailField()
    seats = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_CONFIRMED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at',)

    def __str__(self):
        return f'{self.reference.hex[:8].upper()} — {self.passenger_name}'
