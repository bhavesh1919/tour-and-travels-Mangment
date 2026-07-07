import os
import django
from django.conf import settings

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'common_login.settings')
django.setup()

from accounts.forms import BusForm, FlightForm

def test_bus_form_validation():
    print("Testing BusForm validation...")

    # Valid data
    valid_data = {
        'name': 'Test Bus',
        'source': 'New York',
        'destination': 'Boston',
        'departure_time': '2026-02-15 10:00:00',
        'arrival_time': '2026-02-15 12:00:00',
        'price': 50.00,
        'slots_available': 10
    }

    form = BusForm(data=valid_data)
    if form.is_valid():
        print("✓ Valid bus form passed")
    else:
        print("✗ Valid bus form failed:", form.errors)

    # Invalid data: source == destination
    invalid_data = valid_data.copy()
    invalid_data['destination'] = 'New York'  # Same as source

    form = BusForm(data=invalid_data)
    if not form.is_valid() and 'Source and destination cannot be the same.' in str(form.errors):
        print("✓ Bus form correctly rejected same source and destination")
    else:
        print("✗ Bus form did not reject same source and destination:", form.errors)

def test_flight_form_validation():
    print("\nTesting FlightForm validation...")

    # Valid data
    valid_data = {
        'name': 'Test Flight',
        'source': 'Los Angeles',
        'destination': 'Chicago',
        'departure_time': '2026-02-15 14:00:00',
        'arrival_time': '2026-02-15 16:00:00',
        'price': 200.00,
        'slots_available': 5
    }

    form = FlightForm(data=valid_data)
    if form.is_valid():
        print("✓ Valid flight form passed")
    else:
        print("✗ Valid flight form failed:", form.errors)

    # Invalid data: source == destination
    invalid_data = valid_data.copy()
    invalid_data['destination'] = 'Los Angeles'  # Same as source

    form = FlightForm(data=invalid_data)
    if not form.is_valid() and 'Source and destination cannot be the same.' in str(form.errors):
        print("✓ Flight form correctly rejected same source and destination")
    else:
        print("✗ Flight form did not reject same source and destination:", form.errors)

if __name__ == '__main__':
    test_bus_form_validation()
    test_flight_form_validation()
    print("\nValidation testing completed.")
