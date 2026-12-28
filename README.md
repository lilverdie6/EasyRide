# EasyRide

EasyRide is a Django bus booking application for searching trips, reserving seats,
viewing bookings, and cancelling reservations.

## Run locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cd easyride
../.venv/bin/python manage.py migrate
../.venv/bin/python manage.py seed_easyride
../.venv/bin/python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

The Django admin is available at `http://127.0.0.1:8000/admin/`; create an account with
`python manage.py createsuperuser`.
