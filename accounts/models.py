from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType
import uuid

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    ROLE_CHOICES = [
        ('traveler', 'Traveler'),
        ('user', 'User'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    profile_image = models.ImageField(upload_to='profile_images/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.role}"

class Image(models.Model):
    image = models.ImageField(upload_to='')
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')

    def __str__(self):
        return f"Image for {self.content_object}"

class Bus(models.Model):
    name = models.CharField(max_length=100)
    source = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    slots_available = models.PositiveIntegerField(default=0)
    traveler = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'profile__role': 'traveler'})

    def __str__(self):
        return f"{self.name} from {self.source} to {self.destination} - ${self.price}"

class Flight(models.Model):
    name = models.CharField(max_length=100)
    source = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    slots_available = models.PositiveIntegerField(default=0)
    traveler = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'profile__role': 'traveler'})

    def __str__(self):
        return f"{self.name} from {self.source} to {self.destination} - ${self.price}"

class Hotel(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    check_in = models.CharField(max_length=100)
    check_out = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    slots_available = models.PositiveIntegerField(default=0)
    traveler = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'profile__role': 'traveler'})
    image_set = GenericRelation(Image, related_query_name='hotel')

    def __str__(self):
        return f"{self.name} in {self.location} - ${self.price}"

class Package(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    traveler = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'profile__role': 'traveler'})
    image_set = GenericRelation(Image, related_query_name='package')

    def __str__(self):
        return f"{self.name} - ${self.price}"

class Booking(models.Model):
    SERVICE_CHOICES = [
        ('bus', 'Bus'),
        ('flight', 'Flight'),
        ('hotel', 'Hotel'),
        ('package', 'Package'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'profile__role': 'user'})
    service_type = models.CharField(max_length=10, choices=SERVICE_CHOICES)
    service_id = models.PositiveIntegerField()
    booking_date = models.DateTimeField(auto_now_add=True)
    custom_booking_id = models.UUIDField(default=uuid.uuid4, editable=False, null=True, blank=True)
    number_of_persons = models.PositiveIntegerField(default=1)
    rooms = models.PositiveIntegerField(default=1, null=True, blank=True)
    days = models.PositiveIntegerField(default=1, null=True, blank=True)
    hours = models.PositiveIntegerField(default=0, null=True, blank=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)
    paid = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} booked {self.service_type} {self.service_id}"

    def get_service_name(self):
        if self.service_type == 'bus':
            try:
                bus = Bus.objects.get(pk=self.service_id)
                return bus.name
            except Bus.DoesNotExist:
                return "Unknown Bus"
        elif self.service_type == 'flight':
            try:
                flight = Flight.objects.get(pk=self.service_id)
                return flight.name
            except Flight.DoesNotExist:
                return "Unknown Flight"
        elif self.service_type == 'hotel':
            try:
                hotel = Hotel.objects.get(pk=self.service_id)
                return hotel.name
            except Hotel.DoesNotExist:
                return "Unknown Hotel"
        elif self.service_type == 'package':
            try:
                package = Package.objects.get(pk=self.service_id)
                return package.name
            except Package.DoesNotExist:
                return "Unknown Package"
        return "Unknown Service"

    def get_price(self):
        obj = self.get_service_obj()
        if obj:
            return obj.price
        return 0

    def get_service_obj(self):
        model_map = {
            'bus': Bus,
            'flight': Flight,
            'hotel': Hotel,
            'package': Package
        }
        model_class = model_map.get(self.service_type)
        if model_class:
            try:
                return model_class.objects.get(pk=self.service_id)
            except model_class.DoesNotExist:
                return None
        return None


class Feedback(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'profile__role': 'user'})
    subject = models.CharField(max_length=200)
    message = models.TextField()
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback from {self.user.username}: {self.subject}"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()



from django.db import models

class ChatMessage(models.Model):
    user_message = models.TextField()            # What the user asked
    bot_response = models.TextField()            # Bot's reply
    city_name = models.CharField(max_length=100, blank=True, null=True)   # Name of the city
    famous_places = models.TextField(blank=True, null=True)              # Famous places in the city
    visit_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)  # Price to visit
    timestamp = models.DateTimeField(auto_now_add=True)                  # When message happened

    def __str__(self):
        return f"{self.user_message} -> {self.bot_response} ({self.city_name})"
class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
from django.db import models

class BookingTexi(models.Model):
    CAB_CHOICES = [
        ('prime', 'Prime'),
        ('suv', 'SUV'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('rejected', 'Rejected'),
    ]

    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    pickup = models.CharField(max_length=100)
    drop = models.CharField(max_length=100)
    date = models.DateField()
    time = models.TimeField()
    cab_type = models.CharField(max_length=10, choices=CAB_CHOICES)

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return self.name