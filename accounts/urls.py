from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('traveler-dashboard/', views.traveler_dashboard, name='traveler_dashboard'),
    path('user-dashboard/', views.user_dashboard, name='user_dashboard'),
    path('user-profile/', views.user_profile, name='user_profile'),
    # Bus CRUD
    path('bus/', views.bus_list, name='bus_list'),
    path('bus/create/', views.bus_create, name='bus_create'),
    path('bus/<int:pk>/update/', views.bus_update, name='bus_update'),
    path('bus/<int:pk>/delete/', views.bus_delete, name='bus_delete'),
    # Flight CRUD
    path('flight/', views.flight_list, name='flight_list'),
    path('flight/create/', views.flight_create, name='flight_create'),
    path('flight/<int:pk>/update/', views.flight_update, name='flight_update'),
    path('flight/<int:pk>/delete/', views.flight_delete, name='flight_delete'),
    # Hotel CRUD
    path('hotel/', views.hotel_list, name='hotel_list'),
    path('hotel/create/', views.hotel_create, name='hotel_create'),
    path('hotel/<int:pk>/update/', views.hotel_update, name='hotel_update'),
    path('hotel/<int:pk>/delete/', views.hotel_delete, name='hotel_delete'),
    # Package CRUD
    path('package/', views.package_list, name='package_list'),
    path('package/create/', views.package_create, name='package_create'),
    path('package/<int:pk>/update/', views.package_update, name='package_update'),
    path('package/<int:pk>/delete/', views.package_delete, name='package_delete'),
    # User views
    path('services/', views.services_list, name='services_list'),
    path('bus-services/', views.bus_services, name='bus_services'),
    path('flight-services/', views.flight_services, name='flight_services'),
    path('hotel-services/', views.hotel_services, name='hotel_services'),
    path('package-services/', views.package_services, name='package_services'),
    path('book/<str:service_type>/<int:service_id>/', views.book_service, name='book_service'),
    path('checkout/<str:service_type>/<int:service_id>/', views.checkout, name='checkout'),
    path('payment-success/', views.payment_success, name='payment_success'),
    path('feedback/', views.feedback_create, name='feedback_create'),
    # Admin CRUD for users, feedback, bookings
    path('user/create/', views.user_create, name='user_create'),
    path('user/<int:pk>/update/', views.user_update, name='user_update'),
    path('user/<int:pk>/delete/', views.user_delete, name='user_delete'),
    path('feedback/<int:pk>/update/', views.feedback_update, name='feedback_update'),
    path('feedback/<int:pk>/delete/', views.feedback_delete, name='feedback_delete'),
    path('booking/<int:pk>/delete/', views.booking_delete, name='booking_delete'),
    
    
    path('chat/',views.chatbot_view,name="chat"),
    path('get-response/', views.get_response, name='get_response'),
    
    
    path('contact/', views.contact_view, name='contact_view'),
    path('contactslist/', views.contact_list, name='contact_list'),

    path("pay/", views.pay, name="pay"),
    path('cancel-booking/<str:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('custom-booking/', views.custom_booking, name='custom_booking'),
    path('payment-success/', views.payment_success, name='payment_success'),
    path('create-payment/', views.create_payment, name='create_payment'),
    path('verify-payment/', views.verify_payment, name='verify_payment'),
    
    path('texi/', views.chat_ui, name='texi'),
    path('get-response/', views.get_response, name='get_texi'),

    path('bookingt/', views.bookingt, name='bookingt'),
    path('demo/',views.demo,name='demo'),

    path('texi-list/', views.texi_list, name='texi_list'),
    path('confirm/<int:id>/', views.confirm_texi, name='confirm_texi'),
    path('reject/<int:id>/', views.reject_texi, name='reject_texi'),
]
    
    

    


