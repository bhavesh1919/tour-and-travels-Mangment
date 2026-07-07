import os
import django
from django.test import TestCase, Client
from django.contrib.auth.models import User
from accounts.models import Bus, Flight, Hotel, Package, Booking, Profile
import uuid

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'common_login.settings')
django.setup()

def test_custom_booking_search():
    client = Client()

    # Create a test user (Profile is created automatically by signal)
    user = User.objects.create_user(username='testuser', password='testpass')
    user.profile.role = 'user'
    user.profile.save()

    # Create test data
    Bus.objects.create(name='Test Bus', source='City A', destination='City B', departure_time='10:00', arrival_time='12:00', price=100, slots_available=10, traveler=user)
    Flight.objects.create(name='Test Flight', source='City A', destination='City B', departure_time='14:00', arrival_time='16:00', price=500, slots_available=20, traveler=user)
    Hotel.objects.create(name='Test Hotel', location='City B', check_in='15:00', check_out='10:00', price=200, slots_available=5, traveler=user)

    # Login
    client.login(username='testuser', password='testpass')

    # Test without search query
    response = client.get('/custom-booking/')
    print("Status code without query:", response.status_code)
    print("Buses count without query:", len(response.context['buses']))
    print("Flights count without query:", len(response.context['flights']))
    print("Hotels count without query:", len(response.context['hotels']))

    # Test with search query
    response = client.get('/custom-booking/?q=Test')
    print("Status code with query 'Test':", response.status_code)
    print("Buses count with query 'Test':", len(response.context['buses']))
    print("Flights count with query 'Test':", len(response.context['flights']))
    print("Hotels count with query 'Test':", len(response.context['hotels']))

    # Test with specific query
    response = client.get('/custom-booking/?q=Bus')
    print("Buses count with query 'Bus':", len(response.context['buses']))
    print("Flights count with query 'Bus':", len(response.context['flights']))
    print("Hotels count with query 'Bus':", len(response.context['hotels']))

    # Test with no matches
    response = client.get('/custom-booking/?q=NonExistent')
    print("Buses count with query 'NonExistent':", len(response.context['buses']))
    print("Flights count with query 'NonExistent':", len(response.context['flights']))
    print("Hotels count with query 'NonExistent':", len(response.context['hotels']))

    print("Test completed successfully!")

def test_user_dashboard_with_missing_services():
    client = Client()

    # Create a test user
    user = User.objects.create_user(username='testuser2', password='testpass')
    user.profile.role = 'user'
    user.profile.save()

    # Create existing services
    bus = Bus.objects.create(name='Existing Bus', source='A', destination='B', departure_time='10:00', arrival_time='12:00', price=100, slots_available=10, traveler=user)
    flight = Flight.objects.create(name='Existing Flight', source='A', destination='B', departure_time='14:00', arrival_time='16:00', price=500, slots_available=20, traveler=user)
    hotel = Hotel.objects.create(name='Existing Hotel', location='B', check_in='15:00', check_out='10:00', price=200, slots_available=5, traveler=user)
    package = Package.objects.create(name='Existing Package', description='Test package', price=300, traveler=user)

    # Create bookings with custom_booking_id
    custom_id = uuid.uuid4()
    Booking.objects.create(user=user, service_type='bus', service_id=bus.id, custom_booking_id=custom_id)
    Booking.objects.create(user=user, service_type='flight', service_id=flight.id, custom_booking_id=custom_id)
    Booking.objects.create(user=user, service_type='hotel', service_id=hotel.id, custom_booking_id=custom_id)
    Booking.objects.create(user=user, service_type='package', service_id=package.id, custom_booking_id=custom_id)

    # Create bookings for non-existent services (simulate deletion)
    Booking.objects.create(user=user, service_type='bus', service_id=999, custom_booking_id=custom_id)  # Non-existent bus
    Booking.objects.create(user=user, service_type='package', service_id=999, custom_booking_id=custom_id)  # Non-existent package

    # Create individual booking
    Booking.objects.create(user=user, service_type='bus', service_id=bus.id)

    # Login
    client.login(username='testuser2', password='testpass')

    # Test user_dashboard
    response = client.get('/user-dashboard/')
    print("User dashboard status code:", response.status_code)
    if response.status_code == 200:
        print("Custom packages count:", len(response.context['custom_packages']))
        print("Individual bookings count:", len(response.context['bookings']))
        if response.context['custom_packages']:
            print("First custom package total cost:", response.context['custom_packages'][0]['total_cost'])
        print("User dashboard loads successfully with missing services handled.")
    else:
        print("Error loading user dashboard:", response.content.decode())

    print("User dashboard test completed!")

if __name__ == '__main__':
    test_custom_booking_search()
    test_user_dashboard_with_missing_services()
