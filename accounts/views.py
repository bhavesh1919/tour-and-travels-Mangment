from django.shortcuts import render, redirect, get_object_or_404, reverse
from django.urls import reverse
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from django.conf import settings
from django.core.mail import send_mail
import razorpay
import uuid
from .forms import LoginForm, RegisterForm, BusForm, FlightForm, HotelForm, PackageForm, BookingForm, FeedbackForm, UserProfileForm, CustomBookingForm,ContactForm
from .models import Profile, Bus, Flight, Hotel, Package, Booking, Feedback, Image,Contact
from django.contrib import messages
# def login_view(request):
#     if request.method == 'POST':
#         form = LoginForm(request.POST)
#         if form.is_valid():
#             username = form.cleaned_data['username']
#             password = form.cleaned_data['password']
#             user = authenticate(request, username=username, password=password)
#             if user is not None:
#                 login(request, user)
#                 if user.is_superuser:
#                     return redirect('admin_dashboard')
#                 elif hasattr(user, 'profile') and user.profile.role == 'traveler':
#                     return redirect('traveler_dashboard')
#                 else:
#                     return redirect('user_dashboard')
#             else:
#                 messages.error(request, 'Invalid username and password')
#     else:
#         form = LoginForm()
#     return render(request, 'accounts/login.html', {'form': form})

# def register_view(request):
#     if request.method == 'POST':
#         form = RegisterForm(request.POST)
#         if form.is_valid():
#             user = form.save()
#             login(request, user)
#             # Send email with username and password
#             subject = 'Welcome to Travel App - Your Account Details'
#             message = f'Hello {user.username},\n\nYour account has been created successfully.\n\nUsername: {user.username}\nPassword: {form.cleaned_data["password1"]}\n\nPlease keep this information safe.\n\nBest regards,\nTravel App Team'
#             from_email = settings.EMAIL_HOST_USER
#             recipient_list = [user.email]
#             send_mail(subject, message, from_email, recipient_list, fail_silently=False)
#             if user.profile.role == 'traveler':
#                 return redirect('traveler_dashboard')
#             else:
#                 return redirect('user_dashboard')
#     else:
#         form = RegisterForm()
#     return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)

        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)

                messages.success(request, f'Welcome back, {user.username}! 🎉')

                if user.is_superuser:
                    return redirect('admin_dashboard')
                elif hasattr(user, 'profile') and user.profile.role == 'traveler':
                    return redirect('traveler_dashboard')
                else:
                    return redirect('user_dashboard')
            else:
                messages.error(request, 'Invalid username or password ❌')
        else:
            messages.error(request, 'Form is not valid ❌')
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(request, f'Account created successfully 🎉 Welcome {user.username}!')

            # ⚠️ SECURITY: Avoid sending password in email
            subject = 'Welcome to Travel App'
            message = f'''
Hello {user.username},

Your account has been created successfully.

You can now log in using your credentials.

Best regards,
Travel App Team
'''
            from_email = settings.EMAIL_HOST_USER
            recipient_list = [user.email]

            send_mail(subject, message, from_email, recipient_list, fail_silently=False)

            if hasattr(user, 'profile') and user.profile.role == 'traveler':
                return redirect('traveler_dashboard')
            else:
                return redirect('user_dashboard')
    #     else:
    #         messages.error(request, 'Registration failed. Please fix the errors ❌')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})

@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('login')
    return render(request, 'accounts/admin_dashboard.html')

@login_required
def traveler_dashboard(request):
    if not (hasattr(request.user, 'profile') and request.user.profile.role == 'traveler'):
        return redirect('login')
    return render(request, 'accounts/traveler_dashboard.html')

@login_required
def user_dashboard(request):
    if hasattr(request.user, 'profile') and request.user.profile.role == 'traveler':
        return redirect('traveler_dashboard')
    return render(request, 'accounts/user_dashboard.html')

def logout_view(request):
    logout(request)
    return redirect('login')

# Bus CRUD
@login_required
def bus_list(request):
    if request.user.is_superuser:
        buses = Bus.objects.all()
    elif hasattr(request.user, 'profile') and request.user.profile.role == 'traveler':
        buses = Bus.objects.filter(traveler=request.user)
    else:
        return redirect('login')
    return render(request, 'accounts/bus_list.html', {'buses': buses})

@login_required
def bus_create(request):
    if not (request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.role == 'traveler')):
        return redirect('login')
    if request.method == 'POST':
        form = BusForm(request.POST)
        if form.is_valid():
            bus = form.save(commit=False)
            bus.traveler = request.user
            bus.save()
            return redirect('bus_list')
    else:
        form = BusForm()
    return render(request, 'accounts/bus_form.html', {'form': form})

@login_required
def bus_update(request, pk):
    bus = get_object_or_404(Bus, pk=pk)
    if not (request.user.is_superuser or bus.traveler == request.user):
        return redirect('login')
    if request.method == 'POST':
        form = BusForm(request.POST, instance=bus)
        if form.is_valid():
            form.save()
            return redirect('bus_list')
    else:
        form = BusForm(instance=bus)
    return render(request, 'accounts/bus_form.html', {'form': form})

@login_required
def bus_delete(request, pk):
    bus = get_object_or_404(Bus, pk=pk)
    if not (request.user.is_superuser or bus.traveler == request.user):
        return redirect('login')
    if request.method == 'POST':
        bus.delete()
        return redirect('bus_list')
    return render(request, 'accounts/bus_confirm_delete.html', {'bus': bus})

# Flight CRUD
@login_required
def flight_list(request):
    if request.user.is_superuser:
        flights = Flight.objects.all()
    elif hasattr(request.user, 'profile') and request.user.profile.role == 'traveler':
        flights = Flight.objects.filter(traveler=request.user)
    else:
        return redirect('login')

    # Get search parameters
    source = request.GET.get('source', '')
    destination = request.GET.get('destination', '')
    departure_time = request.GET.get('departure_time', '')

    # Apply filters
    if source:
        flights = flights.filter(source__icontains=source)
    if destination:
        flights = flights.filter(destination__icontains=destination)
    if departure_time:
        try:
            hour, minute = map(int, departure_time.split(':'))
            flights = flights.filter(departure_time__hour=hour, departure_time__minute=minute)
        except ValueError:
            pass  # Ignore invalid time format

    return render(request, 'accounts/flight_list.html', {'flights': flights, 'source': source, 'destination': destination, 'departure_time': departure_time})

@login_required
def flight_create(request):
    if not (request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.role == 'traveler')):
        return redirect('login')
    if request.method == 'POST':
        form = FlightForm(request.POST)
        if form.is_valid():
            flight = form.save(commit=False)
            flight.traveler = request.user
            flight.save()
            return redirect('flight_list')
    else:
        form = FlightForm()
    return render(request, 'accounts/flight_form.html', {'form': form})

@login_required
def flight_update(request, pk):
    flight = get_object_or_404(Flight, pk=pk)
    if not (request.user.is_superuser or flight.traveler == request.user):
        return redirect('login')
    if request.method == 'POST':
        form = FlightForm(request.POST, instance=flight)
        if form.is_valid():
            form.save()
            return redirect('flight_list')
    else:
        form = FlightForm(instance=flight)
    return render(request, 'accounts/flight_form.html', {'form': form})

@login_required
def flight_delete(request, pk):
    flight = get_object_or_404(Flight, pk=pk)
    if not (request.user.is_superuser or flight.traveler == request.user):
        return redirect('login')
    if request.method == 'POST':
        flight.delete()
        return redirect('flight_list')
    return render(request, 'accounts/flight_confirm_delete.html', {'flight': flight})

# Hotel CRUD
@login_required
def hotel_list(request):
    if request.user.is_superuser:
        hotels = Hotel.objects.all()
    elif hasattr(request.user, 'profile') and request.user.profile.role == 'traveler':
        hotels = Hotel.objects.filter(traveler=request.user)
    else:
        return redirect('login')
    return render(request, 'accounts/hotel_list.html', {'hotels': hotels})

@login_required
def hotel_create(request):
    if not (request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.role == 'traveler')):
        return redirect('login')
    if request.method == 'POST':
        form = HotelForm(request.POST, request.FILES)
        if form.is_valid():
            hotel = form.save(commit=False)
            hotel.traveler = request.user
            hotel.save()
            images = request.FILES.getlist('images')
            for image in images:
                Image.objects.create(image=image, content_object=hotel)
            return redirect('hotel_list')
    else:
        form = HotelForm()
    return render(request, 'accounts/hotel_form.html', {'form': form})

@login_required
def hotel_update(request, pk):
    hotel = get_object_or_404(Hotel, pk=pk)
    if not (request.user.is_superuser or hotel.traveler == request.user):
        return redirect('login')
    if request.method == 'POST':
        form = HotelForm(request.POST, instance=hotel)
        if form.is_valid():
            form.save()
            return redirect('hotel_list')
    else:
        form = HotelForm(instance=hotel)
    return render(request, 'accounts/hotel_form.html', {'form': form})

@login_required
def hotel_delete(request, pk):
    hotel = get_object_or_404(Hotel, pk=pk)
    if not (request.user.is_superuser or hotel.traveler == request.user):
        return redirect('login')
    if request.method == 'POST':
        hotel.delete()
        return redirect('hotel_list')
    return render(request, 'accounts/hotel_confirm_delete.html', {'hotel': hotel})

# Package CRUD
@login_required
def package_list(request):
    if request.user.is_superuser:
        packages = Package.objects.all()
    elif hasattr(request.user, 'profile') and request.user.profile.role == 'traveler':
        packages = Package.objects.filter(traveler=request.user)
    else:
        return redirect('login')
    return render(request, 'accounts/package_list.html', {'packages': packages})

@login_required
def package_create(request):
    if not (request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.role == 'traveler')):
        return redirect('login')
    if request.method == 'POST':
        form = PackageForm(request.POST, request.FILES)
        if form.is_valid():
            package = form.save(commit=False)
            package.traveler = request.user
            package.save()
            images = request.FILES.getlist('images')
            for image in images:
                Image.objects.create(image=image, content_object=package)
            return redirect('package_list')
    else:
        form = PackageForm()
    return render(request, 'accounts/package_form.html', {'form': form})

@login_required
def package_update(request, pk):
    package = get_object_or_404(Package, pk=pk)
    if not (request.user.is_superuser or package.traveler == request.user):
        return redirect('login')
    if request.method == 'POST':
        form = PackageForm(request.POST, instance=package)
        if form.is_valid():
            form.save()
            return redirect('package_list')
    else:
        form = PackageForm(instance=package)
    return render(request, 'accounts/package_form.html', {'form': form})

@login_required
def package_delete(request, pk):
    package = get_object_or_404(Package, pk=pk)
    if not (request.user.is_superuser or package.traveler == request.user):
        return redirect('login')
    if request.method == 'POST':
        package.delete()
        return redirect('package_list')
    return render(request, 'accounts/package_confirm_delete.html', {'package': package})

# User views
@login_required
def services_list(request):
    if not (hasattr(request.user, 'profile') and request.user.profile.role == 'user'):
        return redirect('login')
    buses = Bus.objects.all()
    flights = Flight.objects.all()
    hotels = Hotel.objects.all()
    packages = Package.objects.all()

    # Get search parameters
    destination = request.GET.get('destination', '')
    time = request.GET.get('time', '')

    # Apply filters
    if destination:
        buses = buses.filter(destination__icontains=destination)
        flights = flights.filter(destination__icontains=destination)
        hotels = hotels.filter(location__icontains=destination)
        packages = packages.filter(description__icontains=destination)
    if time:
        try:
            hour, minute = map(int, time.split(':'))
            buses = buses.filter(departure_time__hour=hour, departure_time__minute=minute)
            flights = flights.filter(departure_time__hour=hour, departure_time__minute=minute)
        except ValueError:
            pass  # Ignore invalid time format

    return render(request, 'accounts/services_list.html', {'buses': buses, 'flights': flights, 'hotels': hotels, 'packages': packages, 'destination': destination, 'time': time})

@login_required
def bus_services(request):
    if not (hasattr(request.user, 'profile') and request.user.profile.role == 'user'):
        return redirect('login')
    buses = Bus.objects.all()
    destination = request.GET.get('destination', '')
    time = request.GET.get('time', '')
    if destination:
        buses = buses.filter(destination__icontains=destination)
    if time:
        try:
            hour, minute = map(int, time.split(':'))
            buses = buses.filter(departure_time__hour=hour, departure_time__minute=minute)
        except ValueError:
            pass
    return render(request, 'accounts/bus_services.html', {'buses': buses, 'destination': destination, 'time': time})

@login_required
def flight_services(request):
    if not (hasattr(request.user, 'profile') and request.user.profile.role == 'user'):
        return redirect('login')
    flights = Flight.objects.all()
    source = request.GET.get('source', '')
    destination = request.GET.get('destination', '')
    departure_time = request.GET.get('departure_time', '')
    if source:
        flights = flights.filter(source__icontains=source)
    if destination:
        flights = flights.filter(destination__icontains=destination)
    if departure_time:
        try:
            hour, minute = map(int, departure_time.split(':'))
            flights = flights.filter(departure_time__hour=hour, departure_time__minute=minute)
        except ValueError:
            pass
    return render(request, 'accounts/flight_services.html', {'flights': flights, 'source': source, 'destination': destination, 'departure_time': departure_time})

@login_required
def hotel_services(request):
    if not (hasattr(request.user, 'profile') and request.user.profile.role == 'user'):
        return redirect('login')
    hotels = Hotel.objects.prefetch_related('image_set').all()
    location = request.GET.get('location', '')
    if location:
        hotels = hotels.filter(location__icontains=location)
    return render(request, 'accounts/hotel_services.html', {'hotels': hotels, 'location': location})

@login_required
def package_services(request):
    if not (hasattr(request.user, 'profile') and request.user.profile.role == 'user'):
        return redirect('login')
    packages = Package.objects.prefetch_related('image_set').all()
    description = request.GET.get('description', '')
    if description:
        packages = packages.filter(description__icontains=description)
    return render(request, 'accounts/package_services.html', {'packages': packages, 'description': description})

@login_required
def book_service(request, service_type, service_id):
    if not (hasattr(request.user, 'profile') and request.user.profile.role == 'user'):
        return redirect('login')

    hotel_base_price = 0
    other_base_price = 0
    is_hotel = False
    cart_hotels = []

    if service_type == 'custom':
        cart = request.session.get('cart', [])
        if not cart:
            messages.error(request, 'Cart is empty')
            return redirect('custom_booking')
        
        base_amount = sum(item['cost'] for item in cart)
        item_name = "Custom Package"
        index_counter = 0
        for i, item in enumerate(cart):
            if item['type'] == 'hotel':
                is_hotel = True
                hotel_cost = float(item.get('cost', 0))
                hotel_base_price += hotel_cost # keep this for legacy reasons, although unused
                cart_hotels.append({
                    'index': i,
                    'id': item['id'],
                    'name': item['name'],
                    'location': item['details'],
                    'base_price': hotel_cost
                })
            else:
                other_base_price += float(item.get('cost', 0))
    else:
        # Check availability
        if service_type == 'bus':
            obj = get_object_or_404(Bus, pk=service_id)
            if obj.slots_available <= 0:
                messages.error(request, 'No slots available for this bus')
                return redirect('services_list')
        elif service_type == 'flight':
            obj = get_object_or_404(Flight, pk=service_id)
            if obj.slots_available <= 0:
                messages.error(request, 'No slots available for this flight')
                return redirect('services_list')
        elif service_type == 'hotel':
            obj = get_object_or_404(Hotel, pk=service_id)
            if obj.slots_available <= 0:
                messages.error(request, 'No slots available for this hotel')
                return redirect('services_list')
            is_hotel = True
            hotel_base_price = float(obj.price)
        elif service_type == 'package':
            obj = get_object_or_404(Package, pk=service_id)
        else:
            messages.error(request, 'Invalid service type')
            return redirect('services_list')
        
        base_amount = obj.price
        item_name = obj.name
        if not is_hotel:
            other_base_price = float(obj.price)
        else:
            cart_hotels.append({
                'index': 0,
                'id': obj.id,
                'name': obj.name,
                'location': obj.location,
                'base_price': float(obj.price)
            })

    context = {
        'service_type': service_type,
        'service_id': service_id,
        'item_name': item_name,
        'base_amount': base_amount,
        'hotel_base_price': hotel_base_price,
        'other_base_price': other_base_price,
        'is_hotel': is_hotel,
        'cart_hotels': cart_hotels,
        'razorpay_key': settings.RAZORPAY_KEY_ID
    }
    
    # Create booking
    booking = Booking(user=request.user, service_type=service_type, service_id=service_id)
    booking.save()

    # Send booking confirmation email
    service_name = booking.get_service_name()
    subject = f'Booking Confirmation - {service_type.title()} {service_name}'
    message = f'Hello {request.user.username},\n\nYour booking has been confirmed!\n\nService Type: {service_type.title()}\nService Name: {service_name}\nBooking Date: {booking.booking_date}\n\nThank you for choosing our service.\n\nBest regards,\nTravel App Team'
    from_email = settings.EMAIL_HOST_USER
    recipient_list = [request.user.email]
    send_mail(subject, message, from_email, recipient_list, fail_silently=False)

    messages.success(request, f'Booking confirmed for {service_type} {service_name}')
    # # return redirect('user_dashboard')
    # return redirect('pay')  
    return render(request, 'accounts/booking_summary.html', context)  
  
@login_required
def feedback_create(request):
    if not (hasattr(request.user, 'profile') and request.user.profile.role == 'user'):
        return redirect('login')
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.user = request.user
            feedback.save()
            messages.success(request, 'Feedback submitted')
            return redirect('user_dashboard')
    else:
        form = FeedbackForm()
    return render(request, 'accounts/feedback_form.html', {'form': form})

# Update dashboards to pass data
@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('login')
    users = User.objects.filter(profile__role='user')
    travelers = User.objects.filter(profile__role='traveler')
    feedback = Feedback.objects.all()
    bookings = Booking.objects.all()

    # Calculate total bookings and total price
    total_bookings = bookings.count()
    total_price = 0
    for booking in bookings:
        if booking.service_type == 'bus':
            try:
                bus = Bus.objects.get(pk=booking.service_id)
                total_price += bus.price
            except Bus.DoesNotExist:
                pass
        elif booking.service_type == 'flight':
            try:
                flight = Flight.objects.get(pk=booking.service_id)
                total_price += flight.price
            except Flight.DoesNotExist:
                pass
        elif booking.service_type == 'hotel':
            try:
                hotel = Hotel.objects.get(pk=booking.service_id)
                total_price += hotel.price
            except Hotel.DoesNotExist:
                pass
        elif booking.service_type == 'package':
            try:
                package = Package.objects.get(pk=booking.service_id)
                total_price += package.price
            except Package.DoesNotExist:
                pass

    color_classes = ['table-primary', 'table-success', 'table-warning', 'table-info', 'table-secondary']
    color_index = 0
    package_colors = {}

    for booking in bookings:
        if booking.custom_booking_id:
            if booking.custom_booking_id not in package_colors:
                package_colors[booking.custom_booking_id] = color_classes[color_index % len(color_classes)]
                color_index += 1
            booking.color_class = package_colors[booking.custom_booking_id]
        else:
            booking.color_class = ''

    return render(request, 'accounts/admin_dashboard.html', {'users': users, 'travelers': travelers, 'feedback': feedback, 'bookings': bookings, 'total_bookings': total_bookings, 'total_price': total_price})

@login_required
def traveler_dashboard(request):
    if not (hasattr(request.user, 'profile') and request.user.profile.role == 'traveler'):
        return redirect('login')
    packages = Package.objects.filter(traveler=request.user)
    buses = Bus.objects.filter(traveler=request.user)
    flights = Flight.objects.filter(traveler=request.user)
    hotels = Hotel.objects.filter(traveler=request.user)

    # Get bookings for all services offered by this traveler
    package_bookings = Booking.objects.filter(service_type='package', service_id__in=packages.values_list('id', flat=True)).select_related('user')
    bus_bookings = Booking.objects.filter(service_type='bus', service_id__in=buses.values_list('id', flat=True)).select_related('user')
    flight_bookings = Booking.objects.filter(service_type='flight', service_id__in=flights.values_list('id', flat=True)).select_related('user')
    hotel_bookings = Booking.objects.filter(service_type='hotel', service_id__in=hotels.values_list('id', flat=True)).select_related('user')

    # Combine all bookings
    all_bookings = list(package_bookings) + list(bus_bookings) + list(flight_bookings) + list(hotel_bookings)
    all_bookings.sort(key=lambda x: x.booking_date, reverse=True)  # Sort by date descending

    # Calculate total bookings and total price
    total_bookings = len(all_bookings)
    total_price = 0
    for booking in all_bookings:
        if booking.service_type == 'bus':
            try:
                bus = Bus.objects.get(pk=booking.service_id)
                total_price += bus.price
            except Bus.DoesNotExist:
                pass
        elif booking.service_type == 'flight':
            try:
                flight = Flight.objects.get(pk=booking.service_id)
                total_price += flight.price
            except Flight.DoesNotExist:
                pass
        elif booking.service_type == 'hotel':
            try:
                hotel = Hotel.objects.get(pk=booking.service_id)
                total_price += hotel.price
            except Hotel.DoesNotExist:
                pass
        elif booking.service_type == 'package':
            try:
                package = Package.objects.get(pk=booking.service_id)
                total_price += package.price
            except Package.DoesNotExist:
                pass

    return render(request, 'accounts/traveler_dashboard.html', {
        'packages': packages,
        'bookings': all_bookings,
        'total_bookings': total_bookings,
        'total_price': total_price
    })


@login_required
def user_dashboard(request):
    if hasattr(request.user, 'profile') and request.user.profile.role == 'traveler':
        return redirect('traveler_dashboard')

    # Get all bookings for the user
    all_bookings = Booking.objects.filter(user=request.user).order_by('-booking_date')

    # Group bookings by custom_booking_id
    custom_packages = []
    individual_bookings = []

    # Group bookings with custom_booking_id
    grouped = {}
    for booking in all_bookings:
        if booking.custom_booking_id:
            if booking.custom_booking_id not in grouped:
                grouped[booking.custom_booking_id] = []
            grouped[booking.custom_booking_id].append(booking)
        else:
            individual_bookings.append(booking)

    # Create custom package objects with total cost calculation
    for custom_id, bookings in grouped.items():
        total_cost = 0
        for booking in bookings:
            if booking.total_amount is not None:
                total_cost += booking.total_amount
            else:
                if booking.service_type == 'bus':
                    try:
                        bus = Bus.objects.get(pk=booking.service_id)
                        total_cost += bus.price
                    except Bus.DoesNotExist:
                        pass
                elif booking.service_type == 'flight':
                    try:
                        flight = Flight.objects.get(pk=booking.service_id)
                        total_cost += flight.price
                    except Flight.DoesNotExist:
                        pass
                elif booking.service_type == 'hotel':
                    try:
                        hotel = Hotel.objects.get(pk=booking.service_id)
                        total_cost += hotel.price
                    except Hotel.DoesNotExist:
                        pass
                elif booking.service_type == 'package':
                    try:
                        package = Package.objects.get(pk=booking.service_id)
                        total_cost += package.price
                    except Package.DoesNotExist:
                        pass
        custom_packages.append({
            'id': custom_id,
            'booking_date': bookings[0].booking_date,
            'services': bookings,
            'total_cost': total_cost
        })

    return render(request, 'accounts/user_dashboard.html', {
        'custom_packages': custom_packages,
        'bookings': individual_bookings
    })

@login_required
def user_profile(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('user_dashboard')
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, 'accounts/user_profile.html', {'form': form})

# User CRUD for admin
@login_required
def user_create(request):
    if not request.user.is_superuser:
        return redirect('login')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            return redirect('admin_dashboard')
    else:
        form = RegisterForm()
    return render(request, 'accounts/user_form.html', {'form': form})

@login_required
def user_update(request, pk):
    if not request.user.is_superuser:
        return redirect('login')
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = RegisterForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('admin_dashboard')
    else:
        form = RegisterForm(instance=user)
    return render(request, 'accounts/user_form.html', {'form': form})

@login_required
def user_delete(request, pk):
    if not request.user.is_superuser:
        return redirect('login')
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user.delete()
        return redirect('admin_dashboard')
    return render(request, 'accounts/user_confirm_delete.html', {'user': user})

# Feedback CRUD for admin
@login_required
def feedback_update(request, pk):
    if not request.user.is_superuser:
        return redirect('login')
    feedback = get_object_or_404(Feedback, pk=pk)
    if request.method == 'POST':
        form = FeedbackForm(request.POST, instance=feedback)
        if form.is_valid():
            form.save()
            return redirect('admin_dashboard')
    else:
        form = FeedbackForm(instance=feedback)
    return render(request, 'accounts/feedback_form.html', {'form': form})

@login_required
def feedback_delete(request, pk):
    if not request.user.is_superuser:
        return redirect('login')
    feedback = get_object_or_404(Feedback, pk=pk)
    if request.method == 'POST':
        feedback.delete()
        return redirect('admin_dashboard')
    return render(request, 'accounts/feedback_confirm_delete.html', {'feedback': feedback})

# Booking CRUD for admin (only delete)
@login_required
def booking_delete(request, pk):
    if not request.user.is_superuser:
        return redirect('login')
    booking = get_object_or_404(Booking, pk=pk)
    if request.method == 'POST':
        booking.delete()
        return redirect('admin_dashboard')
    return render(request, 'accounts/booking_confirm_delete.html', {'booking': booking})

@login_required
def checkout(request, service_type, service_id):
    if not (hasattr(request.user, 'profile') and request.user.profile.role == 'user'):
        return redirect('login')

    # Get service object and price
    if service_type == 'bus':
        obj = get_object_or_404(Bus, pk=service_id)
        price = obj.price
    elif service_type == 'flight':
        obj = get_object_or_404(Flight, pk=service_id)
        price = obj.price
    elif service_type == 'hotel':
        obj = get_object_or_404(Hotel, pk=service_id)
        price = obj.price
    elif service_type == 'package':
        obj = get_object_or_404(Package, pk=service_id)
        price = obj.price
    else:
        messages.error(request, 'Invalid service type')
        return redirect('services_list')

    # Create Razorpay order
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    amount = int(price * 100)  # Amount in paisa
    order_data = {
        'amount': amount,
        'currency': 'INR',
        'payment_capture': '1'
    }
    order = client.order.create(data=order_data)

    context = {
        'service_type': service_type,
        'service_id': service_id,
        'service_name': obj.name,
        'price': price,
        'order_id': order['id'],
        'amount': amount,
        'key_id': settings.RAZORPAY_KEY_ID,
    }
# def checkout(request):
    
#     if request.method == 'POST':
        
#         return redirect('my_book')
#     cart_items = ['item1', 'item2']  # Example data
#     context = {
#         'cart_items': cart_items,
#         'total': 100
#     }

    return render(request, 'accounts/checkout.html', context)

@login_required
def cancel_booking(request, booking_id):
    if not (hasattr(request.user, 'profile') and request.user.profile.role == 'user'):
        return redirect('login')

    if request.method == 'POST':
        # Check if booking_id is a digit (individual booking pk) or UUID (custom_booking_id)
        if booking_id.isdigit():
            # Individual booking
            booking = get_object_or_404(Booking, pk=int(booking_id), user=request.user)
            bookings_to_cancel = [booking]
        else:
            # Custom package (UUID)
            bookings_to_cancel = Booking.objects.filter(custom_booking_id=booking_id, user=request.user)
            if not bookings_to_cancel.exists():
                messages.error(request, 'No bookings found for this package.')
                return redirect('user_dashboard')

        # Process cancellations
        for booking in bookings_to_cancel:
            # Restore slots
            if booking.service_type == 'bus':
                obj = get_object_or_404(Bus, pk=booking.service_id)
                obj.slots_available += 1
                obj.save()
            elif booking.service_type == 'flight':
                obj = get_object_or_404(Flight, pk=booking.service_id)
                obj.slots_available += 1
                obj.save()
            elif booking.service_type == 'hotel':
                obj = get_object_or_404(Hotel, pk=booking.service_id)
                obj.slots_available += 1
                obj.save()
            # Packages don't have slots

            # Send cancellation email
            service_name = booking.get_service_name()
            subject = f'Booking Cancellation - {booking.service_type.title()} {service_name}'
            message = f'Hello {request.user.username},\n\nYour booking has been cancelled.\n\nService Type: {booking.service_type.title()}\nService Name: {service_name}\nCancellation Date: {booking.booking_date}\n\nYour refundable amount will be processed within 7 working days.\n\nThank you for using our service.\n\nBest regards,\nTravel App Team'
            from_email = settings.EMAIL_HOST_USER
            recipient_list = [request.user.email]
            send_mail(subject, message, from_email, recipient_list, fail_silently=False)

            # Delete booking
            booking.delete()

        if len(bookings_to_cancel) == 1:
            messages.success(request, f'Booking cancelled for {bookings_to_cancel[0].service_type} {service_name}')
        else:
            messages.success(request, f'Package with {len(bookings_to_cancel)} bookings cancelled successfully.')
        return redirect('user_dashboard')

    return redirect('user_dashboard')

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
@login_required
def payment_success(request):
    if request.method == 'POST':
        payment_id = request.POST.get('razorpay_payment_id')
        order_id = request.POST.get('razorpay_order_id')
        signature = request.POST.get('razorpay_signature')
        
        service_type = request.POST.get('service_type')
        service_id = request.POST.get('service_id')
        num_persons_str = request.POST.get('number_of_persons', '1')
        
        if not num_persons_str or num_persons_str == 'null':
            num_persons_str = '1'
        try:
            number_of_persons = int(num_persons_str)
        except ValueError:
            number_of_persons = 1
        
        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
        params_dict = {
            'razorpay_order_id': order_id,
            'razorpay_payment_id': payment_id,
            'razorpay_signature': signature
        }
        try:
            client.utility.verify_payment_signature(params_dict)
        except Exception as e:
            return JsonResponse({'status': 'failed', 'error': 'Payment verification failed'})

        if service_type == 'custom':
            cart = request.session.get('cart', [])
            custom_id = uuid.uuid4()
            for index, item in enumerate(cart):
                if item['type'] == 'hotel':
                    d_type = request.POST.get(f'duration_type_{index}', 'days')
                    rooms_str = request.POST.get(f'booking_rooms_{index}', '1')
                    days_str = request.POST.get(f'booking_days_{index}', '1')
                    item_rooms = int(rooms_str) if rooms_str.isdigit() else 1
                    item_days = int(days_str) if days_str.isdigit() else 1
                    item_hours = 11 if d_type == 'hours' else 0
                    
                    obj = get_object_or_404(Hotel, pk=item['id'])
                    obj.slots_available -= item_rooms
                    obj.save()
                    
                    per_day_price = float(item.get('cost', 0))
                    if d_type == 'hours':
                        item_total = per_day_price * 0.75 * item_rooms
                    else:
                        item_total = per_day_price * item_days * item_rooms
                else:
                    item_rooms = 1
                    item_days = 1
                    item_hours = 0
                    if item['type'] == 'bus':
                        obj = get_object_or_404(Bus, pk=item['id'])
                    elif item['type'] == 'flight':
                        obj = get_object_or_404(Flight, pk=item['id'])
                    
                    obj.slots_available -= number_of_persons
                    obj.save()
                    item_total = float(item.get('cost', 0)) * number_of_persons

                Booking.objects.create(
                    user=request.user,
                    service_type=item['type'],
                    service_id=item['id'],
                    custom_booking_id=custom_id,
                    number_of_persons=number_of_persons,
                    rooms=item_rooms,
                    days=item_days,
                    hours=item_hours,
                    total_amount=item_total,
                    razorpay_order_id=order_id,
                    paid=True
                )
            request.session['cart'] = []
            request.session['current_from'] = request.session.get('search_from', '')
            messages.success(request, f'Custom Package booked successfully for {number_of_persons} person(s).')
            return JsonResponse({"status": "success", "redirect_url": reverse('user_dashboard')})
        else:
            if service_type == 'bus':
                obj = get_object_or_404(Bus, pk=service_id)
            elif service_type == 'flight':
                obj = get_object_or_404(Flight, pk=service_id)
            elif service_type == 'hotel':
                obj = get_object_or_404(Hotel, pk=service_id)
            elif service_type == 'package':
                obj = get_object_or_404(Package, pk=service_id)

            if service_type in ['bus', 'flight', 'hotel']:
                if service_type == 'hotel':
                    d_type = request.POST.get('duration_type_0', 'days')
                    rooms_str = request.POST.get('booking_rooms_0', '1')
                    days_str = request.POST.get('booking_days_0', '1')
                    item_rooms = int(rooms_str) if rooms_str.isdigit() else 1
                    item_days = int(days_str) if days_str.isdigit() else 1
                    item_hours = 11 if d_type == 'hours' else 0

                    obj.slots_available -= item_rooms
                else:
                    obj.slots_available -= number_of_persons
                    item_rooms = 1
                    item_days = 1
                    item_hours = 0
                obj.save()
            
            if service_type == 'hotel':
                per_day_price = float(obj.price)
                if d_type == 'hours':
                    total_amount = per_day_price * 0.75 * item_rooms
                else:
                    total_amount = per_day_price * item_days * item_rooms
            else:
                total_amount = float(obj.price) * number_of_persons
                
            booking = Booking.objects.create(
                user=request.user, 
                service_type=service_type, 
                service_id=service_id,
                number_of_persons=number_of_persons,
                rooms=item_rooms if service_type == 'hotel' else 1,
                days=item_days if service_type == 'hotel' else 1,
                hours=item_hours if service_type == 'hotel' else 0,
                total_amount=total_amount,
                razorpay_order_id=order_id,
                paid=True
            )
            messages.success(request, f'Booking confirmed for {number_of_persons} person(s).')
            return JsonResponse({"status": "success", "redirect_url": reverse('user_dashboard')})

    return JsonResponse({"status": "failed", "error": "Invalid request"})
def pay(request):

    if request.method == 'POST':

        return redirect('user_dashboard')
    cart_items = ['item1', 'item2']  # Example data
    context = {
        'cart_items': cart_items,
        'total': 100
    }
    return render(request, 'accounts/checkout.html', context)


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Bus, Flight, Hotel, Booking
import uuid
import uuid
import razorpay

from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages

from .models import Bus, Flight, Hotel, Booking


@login_required
def custom_booking(request):
    if not (hasattr(request.user, 'profile') and request.user.profile.role == 'user'):
        return redirect('login')

    # ---------------- SEARCH ----------------
    if request.GET.get('from'):
        request.session['search_from'] = request.GET.get('from').strip().lower()
        request.session['search_to'] = request.GET.get('to').strip().lower()
        request.session['current_from'] = request.session['search_from']

    search_from = request.session.get('search_from', '')
    search_to = request.session.get('search_to', '')

    current_from = request.session.get('current_from', search_from)
    current_to = search_to

    # ---------------- DATA ----------------
    all_buses = Bus.objects.all()
    all_flights = Flight.objects.all()
    hotels = Hotel.objects.all()

    buses, flights, reverse_buses, reverse_flights = [], [], [], []

    if current_from and current_to:

        direct_buses = all_buses.filter(
            source__iexact=current_from,
            destination__iexact=current_to
        )

        direct_flights = all_flights.filter(
            source__iexact=current_from,
            destination__iexact=current_to
        )

        other_buses = all_buses.filter(
            source__iexact=current_from
        ).exclude(destination__iexact=current_to)

        other_flights = all_flights.filter(
            source__iexact=current_from
        ).exclude(destination__iexact=current_to)

        buses = list(direct_buses) + list(other_buses)
        flights = list(direct_flights) + list(other_flights)

        hotels = hotels.filter(location__iexact=current_to)

        reverse_buses = all_buses.filter(
            source__iexact=current_to,
            destination__iexact=current_from
        )

        reverse_flights = all_flights.filter(
            source__iexact=current_to,
            destination__iexact=current_from
        )

    elif current_from:
        buses = all_buses.filter(source__iexact=current_from)
        flights = all_flights.filter(source__iexact=current_from)
    else:
        buses = all_buses
        flights = all_flights

    # ---------------- CART ----------------
    cart = request.session.get('cart', [])
    total_cost = sum(item['cost'] for item in cart)

    # ---------------- POST ----------------
    if request.method == "POST":

        # ✅ ADD SERVICE
        if 'add_service' in request.POST:
            service_type = request.POST.get('service_type')
            service_id = request.POST.get('service_id')

            if service_type == 'bus':
                bus = get_object_or_404(Bus, pk=service_id)

                cart.append({
                    'type': 'bus',
                    'id': bus.id,
                    'name': bus.name,
                    'details': f"{bus.source} → {bus.destination} | {bus.departure_time.strftime('%d %b %H:%M')}",
                    'cost': float(bus.price)
                })

                request.session['current_from'] = bus.destination.lower()

            elif service_type == 'flight':
                flight = get_object_or_404(Flight, pk=service_id)

                cart.append({
                    'type': 'flight',
                    'id': flight.id,
                    'name': flight.name,
                    'details': f"{flight.source} → {flight.destination} | {flight.departure_time.strftime('%d %b %H:%M')}",
                    'cost': float(flight.price)
                })

                request.session['current_from'] = flight.destination.lower()

            elif service_type == 'hotel':
                hotel = get_object_or_404(Hotel, pk=service_id)

                cart.append({
                    'type': 'hotel',
                    'id': hotel.id,
                    'name': hotel.name,
                    'details': hotel.location,
                    'cost': float(hotel.price)
                })

            request.session['cart'] = cart
            return redirect('custom_booking')

        # ✅ CLEAR CART
        elif 'clear_cart' in request.POST:
            request.session['cart'] = []
            request.session['current_from'] = search_from
            return redirect('custom_booking')

        # ✅ REMOVE ITEM
        elif 'remove_item' in request.POST:
            index = int(request.POST.get('item_index', -1))
            cart = request.session.get('cart', [])
            if 0 <= index < len(cart):
                cart.pop(index)
                request.session['cart'] = cart
            return redirect('custom_booking')

        # ✅ CREATE RAZORPAY ORDER
        elif 'book_now' in request.POST:

            if not cart:
                return JsonResponse({"error": "Cart is empty"}, status=400)

            client = razorpay.Client(
                auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
            )

            payment = client.order.create({
                "amount": int(total_cost * 100),
                "currency": "INR",
                "payment_capture": 1
            })

            request.session['razorpay_order_id'] = payment['id']

            return JsonResponse({
                "order_id": payment['id'],
                "amount": payment['amount'],
                "key": settings.RAZORPAY_KEY_ID
            })

    return render(request, 'accounts/custom_booking.html', {
        'buses': buses,
        'flights': flights,
        'hotels': hotels,
        'reverse_buses': reverse_buses,
        'reverse_flights': reverse_flights,
        'cart_items': cart,
        'total_cost': total_cost,
        'search_from': search_from,
        'search_to': search_to,
    })



# ------------------------------------------------
from django.shortcuts import render
from django.http import JsonResponse
from .models import ChatMessage

def get_bot_response(user_msg):
    """
    Fetch bot response from DB or handle greetings
    """
    user_msg_lower = user_msg.strip().lower()

    # Handle greetings like "hi", "hello"
    greetings = ["hi", "hello", "hey"]
    if user_msg_lower in greetings:
        bot_reply = "Hello! I am here to help you with information about cities."
        return bot_reply, None, None, None

    # Search city info from ChatMessage table
    chat = ChatMessage.objects.filter(city_name__icontains=user_msg).first()
    if chat:
        bot_reply = f"{chat.bot_response} Famous places: {chat.famous_places}. Approx visit price: ₹{chat.visit_price}"
        return bot_reply, chat.city_name, chat.famous_places, chat.visit_price

    # Default response if city not found
    bot_reply = "Sorry, I don't have info about that city."
    return bot_reply, None, None, None

# Chat page view
def chatbot_view(request):
    # Initial greeting shown on page load
    initial_message = "Hi! How can I help you for information about cities?"
    return render(request, "accounts/chat.html", {"initial_message": initial_message})

# AJAX endpoint to handle user messages
def get_response(request):
    if request.method == "POST":
        user_msg = request.POST.get("message")

        # Get bot reply
        bot_msg, city_name, famous_places, visit_price = get_bot_response(user_msg)

        # Save conversation to DB
        ChatMessage.objects.create(
            user_message=user_msg,
            bot_response=bot_msg,
            city_name=city_name,
            famous_places=famous_places,
            visit_price=visit_price
        )

        return JsonResponse({"bot_message": bot_msg})


import razorpay
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt


@csrf_exempt
def create_payment(request):
    if request.method == "POST":

        amount = int(request.POST.get("amount"))

        client = razorpay.Client(
            auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
        )

        order = client.order.create({
            "amount": amount * 100,
            "currency": "INR",
            "payment_capture": 1
        })

        return JsonResponse({
            "order_id": order['id'],
            "amount": order['amount'],
            "key": settings.RAZORPAY_KEY_ID
        })


@csrf_exempt
def verify_payment(request):
    if request.method == "POST":
        return JsonResponse({"status": "success"})
    

# @login_required
# def book_service(request, service_type, service_id):

#     if service_type == 'bus':
#         item = Bus.objects.get(id=service_id)

#     elif service_type == 'flight':
#         item = Flight.objects.get(id=service_id)

#     elif service_type == 'hotel':
#         item = Hotel.objects.get(id=service_id)

#     return render(request, 'accounts/booking_page.html', {
#         'item': item,
#         'type': service_type,
#         'price': item.price
#     })

def contact_view(request):
    form = ContactForm()
    success = False

    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            success = True
            form = ContactForm()

    return render(request, "contact.html", {"form": form, "success": success})


def contact_list(request):
    contacts = Contact.objects.all().order_by('-created_at')
    return render(request, 'contact_list.html', {'contacts': contacts})


from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from .models import BookingTexi
from .forms import BookingTexiForm


# ---------------- CHAT ----------------
def chat_ui(request):
    return render(request, 'chat.html')


def get_response(request):
    choice = request.GET.get('choice')
    cab = request.GET.get('cab')

    if choice == "prime":
        return JsonResponse({
            'message': "Prime ₹11/km (min 300km)\nBook now?",
            'next': 'confirm',
            'cab': 'prime'
        })

    elif choice == "suv":
        return JsonResponse({
            'message': "SUV ₹14/km (min 300km)\nBook now?",
            'next': 'confirm',
            'cab': 'suv'
        })

    elif choice == "yes":
        return JsonResponse({
            'redirect': f'/bookingt/?cab={cab}'
        })

    return JsonResponse({'message': "Select option"})


# ---------------- DISTANCE ----------------
def get_distance(pickup, drop):
    pickup = pickup.strip().lower()
    drop = drop.strip().lower()

    # routes = {
    #     ("ahmedabad", "surat"): 270,
    #     ("ahmedabad", "vadodara"): 110,
    #     ("ahmedabad", "rajkot"): 215,
    # }
    routes = {
    # Gujarat
    ("ahmedabad", "surat"): 270,
    ("ahmedabad", "vadodara"): 110,
    ("ahmedabad", "rajkot"): 215,
    ("ahmedabad", "gandhinagar"): 25,
    ("ahmedabad", "anand"): 65,
    ("ahmedabad", "nadiad"): 60,
    ("ahmedabad", "mehsana"): 75,
    ("ahmedabad", "bhavnagar"): 170,
    ("ahmedabad", "jamnagar"): 330,
    ("ahmedabad", "junagadh"): 320,
    ("ahmedabad", "porbandar"): 360,
    ("ahmedabad", "bharuch"): 190,
    ("ahmedabad", "ankleshwar"): 200,
    ("ahmedabad", "surendranagar"): 120,
    ("ahmedabad", "godhra"): 150,
    ("ahmedabad", "palanpur"): 145,
    ("ahmedabad", "valsad"): 320,
    ("ahmedabad", "navsari"): 290,
    ("ahmedabad", "vapi"): 350,
    ("ahmedabad", "amreli"): 290,
    ("ahmedabad", "morbi"): 200,
    ("ahmedabad", "botad"): 130,
    ("ahmedabad", "dahod"): 200,
    ("ahmedabad", "modasa"): 100,

    # India Major Cities
    ("ahmedabad", "mumbai"): 530,
    ("ahmedabad", "delhi"): 950,
    ("ahmedabad", "jaipur"): 660,
    ("ahmedabad", "udaipur"): 260,
    ("ahmedabad", "indore"): 390,
    ("ahmedabad", "bhopal"): 500,
    ("ahmedabad", "nagpur"): 800,
    ("ahmedabad", "pune"): 660,
    ("ahmedabad", "bangalore"): 1490,
    ("ahmedabad", "chennai"): 1820,
    ("ahmedabad", "hyderabad"): 1200,
    ("ahmedabad", "kolkata"): 1600,
    ("ahmedabad", "lucknow"): 1100,
    ("ahmedabad", "kanpur"): 1000,
    ("ahmedabad", "agra"): 800,
    ("ahmedabad", "varanasi"): 1300,
    ("ahmedabad", "amritsar"): 1350,
    ("ahmedabad", "chandigarh"): 1100,
    ("ahmedabad", "goa"): 950,
    ("ahmedabad", "coimbatore"): 1850,
}

    return routes.get((pickup, drop), 300)


# ---------------- PRICE ----------------
def calculate_price(distance, cab_type):
    rate = 11 if cab_type == "prime" else 14

    if distance < 300:
        distance = 300

    return distance * rate, distance


# ---------------- BOOKINGT FORM ----------------
def bookingt(request):
    cab = request.GET.get('cab') 
    if request.method == "POST":
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        pickup = request.POST.get('pickup')
        drop = request.POST.get('drop')
        date = request.POST.get('date')
        time = request.POST.get('time')
        cab_type = request.POST.get('cab_type')

        print(name, phone, pickup, drop, date, cab_type,email)  # DEBUG

        # distance
        distance = get_distance(pickup, drop)

        # price
        price, final_km = calculate_price(distance, cab_type)

        # save
        BookingTexi.objects.create(
            name=name,
            phone=phone,
            email=email,
            pickup=pickup,
            drop=drop,
            date=date,
            time=time,
            cab_type=cab_type
        )

        return render(request, 'success.html', {
            'price': price,
            'distance': final_km
        })

    return render(request, 'bookingt.html', {
        "cab": cab
    })
# ---------------- LIST ----------------
def texi_list(request):
    bookings = BookingTexi.objects.all()
    return render(request, 'texi_list.html', {'bookings': bookings})


# ---------------- CONFIRM ----------------
def confirm_texi(request, id):
    # b = get_object_or_404(BookingTexi, id=id)
    # b.status = 'confirmed'
    # b.save()
    # return redirect('texi_list')
    booking = get_object_or_404(BookingTexi, id=id)
    booking.status = 'confirmed'
    booking.save()

    # 📧 Send confirmation email
    subject = f'Texi Booking Confirmed - {booking.cab_type.title()}'

    message = f'''Hello {booking.name},

Your texi booking has been CONFIRMED.

📍 Route: {booking.pickup} → {booking.drop}
🚖 Cab Type: {booking.cab_type.title()}
📅 Date: {booking.date}
⏰ Time: {booking.time}

Our driver will contact you soon.

Thank you for choosing our service!

Best regards,
Texi Service Team
'''

    from_email = settings.EMAIL_HOST_USER
    recipient_list = [booking.email]

    send_mail(subject, message, from_email, recipient_list, fail_silently=False)

    return redirect('texi_list')

# ---------------- REJECT ----------------
def reject_texi(request, id):
    # b = get_object_or_404(BookingTexi, id=id)
    # b.status = 'rejected'
    # b.save()
    # return redirect('texi_list')
    booking = get_object_or_404(BookingTexi, id=id)
    booking.status = 'rejected'
    booking.save()

    # 📧 Send rejection email
    subject = f'Texi Booking Rejected - {booking.cab_type.title()}'

    message = f'''Hello {booking.name},

We regret to inform you that your texi booking has been REJECTED.

📍 Route: {booking.pickup} → {booking.drop}
🚖 Cab Type: {booking.cab_type.title()}
📅 Date: {booking.date}
⏰ Time: {booking.time}

Please try again later or contact support.

Thank you for understanding.

Best regards,
Texi Service Team
'''

    from_email = settings.EMAIL_HOST_USER
    recipient_list = [booking.email]

    send_mail(subject, message, from_email, recipient_list, fail_silently=False)

    return redirect('texi_list')


def demo(request):
    return render(request, 'accounts/demo.html')