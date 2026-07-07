from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Profile, Bus, Flight, Hotel, Package, Booking, Feedback,Contact

class LoginForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your username'})
    )
    password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter your password'})
    )

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not username:
            raise ValidationError('Username is required.')
        if len(username) < 3:
            raise ValidationError('Username must be at least 3 characters long.')
        return username

    def clean_password(self):
        password = self.cleaned_data.get('password')
        if not password:
            raise ValidationError('Password is required.')
        return password

class RegisterForm(UserCreationForm):
    role = forms.ChoiceField(
        choices=[('traveler', 'Traveler'), ('user', 'User')],
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'role']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'placeholder': 'Enter username'})
        self.fields['email'].widget.attrs.update({'placeholder': 'Enter email'})
        self.fields['password1'].widget.attrs.update({'placeholder': 'Enter password'})
        self.fields['password2'].widget.attrs.update({'placeholder': 'Confirm password'})

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not username:
            raise ValidationError('Username is required.')
        if len(username) < 3:
            raise ValidationError('Username must be at least 3 characters long.')
        if User.objects.filter(username=username).exists():
            raise ValidationError('Username already exists.')
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            raise ValidationError('Email is required.')
        if User.objects.filter(email=email).exists():
            raise ValidationError('Email already exists.')
        return email

    def clean_password1(self):
        password1 = self.cleaned_data.get('password1')
        if not password1:
            raise ValidationError('Password is required.')
        if len(password1) < 8:
            raise ValidationError('Password must be at least 8 characters long.')
        return password1

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise ValidationError('Passwords do not match.')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # The profile is already created by the post_save signal, so update it
            user.profile.role = self.cleaned_data['role']
            user.profile.save()
        return user

class BusForm(forms.ModelForm):
    class Meta:
        model = Bus
        fields = ['name', 'source', 'destination', 'departure_time', 'arrival_time', 'price', 'slots_available']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].widget.attrs.update({'placeholder': 'Enter bus name'})
        self.fields['source'].widget.attrs.update({'placeholder': 'Enter source'})
        self.fields['destination'].widget.attrs.update({'placeholder': 'Enter destination'})
        self.fields['price'].widget.attrs.update({'placeholder': 'Enter price'})
        self.fields['slots_available'].widget.attrs.update({'placeholder': 'Enter available slots'})

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if not name:
            raise ValidationError('Bus name is required.')
        if len(name) < 2:
            raise ValidationError('Bus name must be at least 2 characters long.')
        return name

    def clean_source(self):
        source = self.cleaned_data.get('source')
        if not source:
            raise ValidationError('Source is required.')
        return source

    def clean_destination(self):
        destination = self.cleaned_data.get('destination')
        if not destination:
            raise ValidationError('Destination is required.')
        return destination

    def clean_departure_time(self):
        departure_time = self.cleaned_data.get('departure_time')
        if not departure_time:
            raise ValidationError('Departure time is required.')
        if departure_time <= timezone.now():
            raise ValidationError('Departure time must be in the future.')
        return departure_time

    def clean_arrival_time(self):
        arrival_time = self.cleaned_data.get('arrival_time')
        departure_time = self.cleaned_data.get('departure_time')
        if not arrival_time:
            raise ValidationError('Arrival time is required.')
        if departure_time and arrival_time <= departure_time:
            raise ValidationError('Arrival time must be after departure time.')
        return arrival_time

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is None or price <= 0:
            raise ValidationError('Price must be a positive number.')
        return price

    def clean_slots_available(self):
        slots = self.cleaned_data.get('slots_available')
        if slots is None or slots < 0:
            raise ValidationError('Slots available must be a non-negative integer.')
        return slots

    def clean(self):
        cleaned_data = super().clean()
        source = cleaned_data.get('source')
        destination = cleaned_data.get('destination')
        if source and destination and source.lower() == destination.lower():
            raise ValidationError('Source and destination cannot be the same.')
        return cleaned_data

class FlightForm(forms.ModelForm):
    class Meta:
        model = Flight
        fields = ['name', 'source', 'destination', 'departure_time', 'arrival_time', 'price', 'slots_available']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].widget.attrs.update({'placeholder': 'Enter flight name'})
        self.fields['source'].widget.attrs.update({'placeholder': 'Enter source'})
        self.fields['destination'].widget.attrs.update({'placeholder': 'Enter destination'})
        self.fields['price'].widget.attrs.update({'placeholder': 'Enter price'})
        self.fields['slots_available'].widget.attrs.update({'placeholder': 'Enter available slots'})

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if not name:
            raise ValidationError('Flight name is required.')
        if len(name) < 2:
            raise ValidationError('Flight name must be at least 2 characters long.')
        return name

    def clean_source(self):
        source = self.cleaned_data.get('source')
        if not source:
            raise ValidationError('Source is required.')
        return source

    def clean_destination(self):
        destination = self.cleaned_data.get('destination')
        if not destination:
            raise ValidationError('Destination is required.')
        return destination

    def clean_departure_time(self):
        departure_time = self.cleaned_data.get('departure_time')
        if not departure_time:
            raise ValidationError('Departure time is required.')
        if departure_time <= timezone.now():
            raise ValidationError('Departure time must be in the future.')
        return departure_time

    def clean_arrival_time(self):
        arrival_time = self.cleaned_data.get('arrival_time')
        departure_time = self.cleaned_data.get('departure_time')
        if not arrival_time:
            raise ValidationError('Arrival time is required.')
        if departure_time and arrival_time <= departure_time:
            raise ValidationError('Arrival time must be after departure time.')
        return arrival_time

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is None or price <= 0:
            raise ValidationError('Price must be a positive number.')
        return price

    def clean_slots_available(self):
        slots = self.cleaned_data.get('slots_available')
        if slots is None or slots < 0:
            raise ValidationError('Slots available must be a non-negative integer.')
        return slots

    def clean(self):
        cleaned_data = super().clean()
        source = cleaned_data.get('source')
        destination = cleaned_data.get('destination')
        if source and destination and source.lower() == destination.lower():
            raise ValidationError('Source and destination cannot be the same.')
        return cleaned_data

class HotelForm(forms.ModelForm):
    images = forms.FileField(required=False)

    class Meta:
        model = Hotel
        # fields = ['name', 'location', 'price', 'slots_available']
        fields = ['name', 'location', 'check_in', 'check_out', 'price', 'slots_available']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].widget.attrs.update({'placeholder': 'Enter hotel name'})
        self.fields['location'].widget.attrs.update({'placeholder': 'Enter location'})
        self.fields['price'].widget.attrs.update({'placeholder': 'Enter price'})
        self.fields['slots_available'].widget.attrs.update({'placeholder': 'Enter available slots'})

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if not name:
            raise ValidationError('Hotel name is required.')
        if len(name) < 2:
            raise ValidationError('Hotel name must be at least 2 characters long.')
        return name

    def clean_location(self):
        location = self.cleaned_data.get('location')
        if not location:
            raise ValidationError('Location is required.')
        return location

    def clean_check_in(self):
        check_in = self.cleaned_data.get('check_in')
        if not check_in:
            raise ValidationError('Check-in time is required.')
        return check_in

    def clean_check_out(self):
        check_out = self.cleaned_data.get('check_out')
        check_in = self.cleaned_data.get('check_in')
        if not check_out:
            raise ValidationError('Check-out time is required.')
        if check_in and check_out <= check_in:
            raise ValidationError('Check-out time must be after check-in time.')
        return check_out

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is None or price <= 0:
            raise ValidationError('Price must be a positive number.')
        return price

    def clean_slots_available(self):
        slots = self.cleaned_data.get('slots_available')
        if slots is None or slots < 0:
            raise ValidationError('Slots available must be a non-negative integer.')
        return slots

class PackageForm(forms.ModelForm):
    images = forms.FileField(required=False)

    class Meta:
        model = Package
        fields = ['name', 'description', 'price']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].widget.attrs.update({'placeholder': 'Enter package name'})
        self.fields['description'].widget.attrs.update({'placeholder': 'Enter description'})
        self.fields['price'].widget.attrs.update({'placeholder': 'Enter price'})

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if not name:
            raise ValidationError('Package name is required.')
        if len(name) < 2:
            raise ValidationError('Package name must be at least 2 characters long.')
        return name

    def clean_description(self):
        description = self.cleaned_data.get('description')
        if not description:
            raise ValidationError('Description is required.')
        if len(description) < 10:
            raise ValidationError('Description must be at least 10 characters long.')
        return description

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is None or price <= 0:
            raise ValidationError('Price must be a positive number.')
        return price

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['service_type', 'service_id']
        
    check_in = forms.TimeField(
        input_formats=['%I %p', '%I:%M %p'],  # 10 AM, 10:30 PM
        widget=forms.TimeInput(format='%I %p', attrs={'placeholder': '10 AM'})
    )
    
    check_out = forms.TimeField(
        input_formats=['%I %p', '%I:%M %p'],
        widget=forms.TimeInput(format='%I %p', attrs={'placeholder': '10 PM'})
    )

    def clean_service_type(self):
        service_type = self.cleaned_data.get('service_type')
        if not service_type:
            raise ValidationError('Service type is required.')
        if service_type not in ['bus', 'flight', 'hotel', 'package']:
            raise ValidationError('Invalid service type.')
        return service_type

    def clean_service_id(self):
        service_id = self.cleaned_data.get('service_id')
        if service_id is None or service_id <= 0:
            raise ValidationError('Service ID must be a positive integer.')
        return service_id

class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['subject', 'message']

class UserProfileForm(forms.ModelForm):
    profile_image = forms.ImageField(required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and hasattr(self.instance, 'profile'):
            self.fields['profile_image'].initial = self.instance.profile.profile_image

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            if hasattr(user, 'profile'):
                user.profile.profile_image = self.cleaned_data.get('profile_image')
                user.profile.save()
        return user

class CustomBookingForm(forms.Form):
    bus = forms.ModelChoiceField(queryset=Bus.objects.all(), required=False, empty_label="Select Bus")
    flight = forms.ModelChoiceField(queryset=Flight.objects.all(), required=False, empty_label="Select Flight")
    hotel = forms.ModelChoiceField(queryset=Hotel.objects.all(), required=False, empty_label="Select Hotel")
    hotel_days = forms.IntegerField(min_value=1, required=False, initial=1, label="Hotel Stay Days")

    def clean(self):
        cleaned_data = super().clean()
        bus = cleaned_data.get('bus')
        flight = cleaned_data.get('flight')
        hotel = cleaned_data.get('hotel')
        hotel_days = cleaned_data.get('hotel_days')

        if not bus and not flight and not hotel:
            raise ValidationError('At least one service (bus, flight, or hotel) must be selected.')

        if hotel and not hotel_days:
            raise ValidationError('Hotel stay days are required if hotel is selected.')

        if hotel_days and not hotel:
            raise ValidationError('Hotel must be selected if hotel days are specified.')

        return cleaned_data
class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['name', 'email', 'subject', 'message']
        
from django import forms
from .models import BookingTexi

class BookingTexiForm(forms.ModelForm):
    class Meta:
        model = BookingTexi
        fields = '__all__'