# TODO: Implement Custom Package Details in User Dashboard

## Steps to Complete
- [x] Add `custom_booking_id` field to Booking model in models.py
- [x] Create and run migration for the new field
- [x] Modify custom_booking view to generate unique custom_booking_id and assign to bookings
- [x] Update user_dashboard view to group bookings by custom_booking_id and pass grouped data
- [x] Update user_dashboard.html to display custom packages with details
- [x] Test the custom booking and dashboard display
