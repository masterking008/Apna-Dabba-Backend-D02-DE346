from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from apnadabba.models import *
from datetime import datetime, time

class Command(BaseCommand):
    help = 'Populate database with sample data'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')
        
        # Clear existing data first
        self.stdout.write('Clearing existing data...')
        
        # Delete in proper order to avoid foreign key constraints
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        # Delete sample users and all related data
        sample_users = User.objects.filter(username__contains='@example.com')
        if sample_users.exists():
            self.stdout.write(f'Deleting {sample_users.count()} existing sample users...')
            sample_users.delete()
        
        # Clear other sample data
        MealType.objects.all().delete()
        Hostel.objects.all().delete()
        
        # Create Hostels
        hostels = [
            {'name': 'Hostel 1', 'code': 'H1', 'address': 'Campus Block A', 'is_active': True},
            {'name': 'Hostel 2', 'code': 'H2', 'address': 'Campus Block B', 'is_active': True},
            {'name': 'Hostel 3', 'code': 'H3', 'address': 'Campus Block C', 'is_active': True},
        ]
        
        for hostel_data in hostels:
            hostel, created = Hostel.objects.get_or_create(
                code=hostel_data['code'],
                defaults=hostel_data
            )
            if created:
                self.stdout.write(f'Created hostel: {hostel.name}')

        # Create Meal Types
        meal_types = [
            {'name': 'breakfast', 'icon': '🍳', 'start_time': time(7, 0), 'end_time': time(10, 0)},
            {'name': 'lunch', 'icon': '🍛', 'start_time': time(12, 0), 'end_time': time(15, 0)},
            {'name': 'snacks', 'icon': '🍪', 'start_time': time(16, 0), 'end_time': time(18, 0)},
            {'name': 'dinner', 'icon': '🍽️', 'start_time': time(19, 0), 'end_time': time(22, 0)},
        ]
        
        for meal_data in meal_types:
            meal_type, created = MealType.objects.get_or_create(
                name=meal_data['name'],
                defaults=meal_data
            )
            if created:
                self.stdout.write(f'Created meal type: {meal_type.name}')
        
        # Create Sample Users
        users_data = [
            {
                'username': 'student1@example.com',
                'email': 'student1@example.com',
                'first_name': 'Rahul',
                'last_name': 'Kumar',
                'password': 'password123',
                'user_type': 'student',
                'phone': '9876543210',
                'roll_number': 'CS21B001',
                'hostel_id': 1,
                'room_number': 'A-101'
            },
            {
                'username': 'student2@example.com',
                'email': 'student2@example.com',
                'first_name': 'Priya',
                'last_name': 'Singh',
                'password': 'password123',
                'user_type': 'student',
                'phone': '9876543211',
                'roll_number': 'CS21B002',
                'hostel_id': 2,
                'room_number': 'B-201'
            },
            {
                'username': 'mess1@example.com',
                'email': 'mess1@example.com',
                'first_name': 'Suresh',
                'last_name': 'Patel',
                'password': 'password123',
                'user_type': 'mess_worker',
                'phone': '9876543212',
                'employee_id': 'EMP001',
                'hostel_id': 1,
                'shift_start': time(6, 0),
                'shift_end': time(14, 0)
            },
            {
                'username': 'delivery1@example.com',
                'email': 'delivery1@example.com',
                'first_name': 'Amit',
                'last_name': 'Sharma',
                'password': 'password123',
                'user_type': 'delivery_partner',
                'phone': '9876543213',
                'partner_id': 'DEL001',
                'vehicle_type': 'Bike',
                'vehicle_number': 'MH12AB1234',
                'is_available': True,
                'current_location': 'Campus Gate'
            }
        ]

        for user_data in users_data:
            try:
                user = User.objects.create(
                    username=user_data['username'],
                    email=user_data['email'],
                    first_name=user_data['first_name'],
                    last_name=user_data['last_name'],
                    phone=user_data['phone'],
                    user_type=user_data['user_type']
                )
                user.set_password(user_data['password'])
                user.save()
                self.stdout.write(f'Created user: {user.username}')

                # Create user profile based on type
                if user_data['user_type'] == 'student':
                    hostel = Hostel.objects.get(id=user_data['hostel_id'])
                    StudentProfile.objects.create(
                        user=user,
                        roll_number=user_data['roll_number'],
                        hostel=hostel,
                        room_number=user_data['room_number']
                    )
                    # Create wallet for student
                    Wallet.objects.create(user=user)
                    
                elif user_data['user_type'] == 'mess_worker':
                    hostel = Hostel.objects.get(id=user_data['hostel_id'])
                    MessWorkerProfile.objects.create(
                        user=user,
                        employee_id=user_data['employee_id'],
                        hostel=hostel,
                        shift_start=user_data['shift_start'],
                        shift_end=user_data['shift_end']
                    )
                    
                elif user_data['user_type'] == 'delivery_partner':
                    DeliveryPartnerProfile.objects.create(
                        user=user,
                        partner_id=user_data['partner_id'],
                        vehicle_type=user_data['vehicle_type'],
                        vehicle_number=user_data['vehicle_number'],
                        is_available=user_data['is_available'],
                        current_location=user_data['current_location']
                    )
            except Exception as e:
                self.stdout.write(f'Error creating user {user_data["username"]}: {e}')

        # Create Menu Items
        menu_items = [
            # Breakfast
            {'name': 'Poha', 'meal_type': 'breakfast', 'hostel_id': 1, 'is_available': True},
            {'name': 'Upma', 'meal_type': 'breakfast', 'hostel_id': 1, 'is_available': True},
            {'name': 'Bread Butter', 'meal_type': 'breakfast', 'hostel_id': 2, 'is_available': True},
            {'name': 'Paratha', 'meal_type': 'breakfast', 'hostel_id': 2, 'is_available': True},
            
            # Lunch
            {'name': 'Dal Rice', 'meal_type': 'lunch', 'hostel_id': 1, 'is_available': True},
            {'name': 'Roti', 'meal_type': 'lunch', 'hostel_id': 1, 'is_available': True},
            {'name': 'Sabzi', 'meal_type': 'lunch', 'hostel_id': 1, 'is_available': True},
            {'name': 'Biryani', 'meal_type': 'lunch', 'hostel_id': 2, 'is_available': True},
            {'name': 'Raita', 'meal_type': 'lunch', 'hostel_id': 2, 'is_available': True},
            
            # Snacks
            {'name': 'Samosa', 'meal_type': 'snacks', 'hostel_id': 1, 'is_available': True},
            {'name': 'Tea', 'meal_type': 'snacks', 'hostel_id': 1, 'is_available': True},
            {'name': 'Coffee', 'meal_type': 'snacks', 'hostel_id': 2, 'is_available': True},
            
            # Dinner
            {'name': 'Chapati', 'meal_type': 'dinner', 'hostel_id': 1, 'is_available': True},
            {'name': 'Dal', 'meal_type': 'dinner', 'hostel_id': 1, 'is_available': True},
            {'name': 'Rice', 'meal_type': 'dinner', 'hostel_id': 2, 'is_available': True},
        ]

        # Get mess worker for created_by field (after users are created)
        try:
            mess_worker = User.objects.get(username='mess1@example.com')
        except User.DoesNotExist:
            self.stdout.write('Mess worker not found, skipping menu items')
            return
        
        for item_data in menu_items:
            meal_type = MealType.objects.get(name=item_data['meal_type'])
            hostel = Hostel.objects.get(id=item_data['hostel_id'])
            
            menu_item, created = MenuItem.objects.get_or_create(
                name=item_data['name'],
                meal_type=meal_type,
                hostel=hostel,
                defaults={
                    'is_available': item_data['is_available'],
                    'created_by': mess_worker
                }
            )
            if created:
                self.stdout.write(f'Created menu item: {menu_item.name}')

        # Create Extra Items
        extra_items = [
            {'name': 'Lassi', 'price': 15.00, 'is_available': True},
            {'name': 'Chhass', 'price': 10.00, 'is_available': True},
            {'name': 'Curd', 'price': 12.00, 'is_available': True},
            {'name': 'Pickle', 'price': 5.00, 'is_available': True},
            {'name': 'Papad', 'price': 8.00, 'is_available': True},
        ]

        # Get first hostel for extra items
        first_hostel = Hostel.objects.first()
        
        for extra_data in extra_items:
            extra_item, created = ExtraItem.objects.get_or_create(
                name=extra_data['name'],
                defaults={
                    **extra_data,
                    'created_by': mess_worker,
                    'hostel': first_hostel
                }
            )
            if created:
                self.stdout.write(f'Created extra item: {extra_item.name}')

        # Create Delivery Addresses
        student_user = User.objects.get(username='student1@example.com')
        addresses = [
            {'user': student_user, 'name': 'Room A-101', 'full_address': 'Hostel 1, Block A, Room 101', 'hub_supported': True, 'is_default': True},
            {'user': student_user, 'name': 'Library', 'full_address': 'Central Library, Ground Floor', 'hub_supported': False, 'is_default': False},
            {'user': student_user, 'name': 'Canteen', 'full_address': 'Main Canteen, Food Court', 'hub_supported': True, 'is_default': False},
        ]

        for addr_data in addresses:
            address, created = Address.objects.get_or_create(
                user=addr_data['user'],
                name=addr_data['name'],
                defaults=addr_data
            )
            if created:
                self.stdout.write(f'Created address: {address.name}')

        # Create Sample Orders
        lunch_meal = MealType.objects.get(name='lunch')
        dal_rice = MenuItem.objects.get(name='Dal Rice')
        roti = MenuItem.objects.get(name='Roti')
        lassi = ExtraItem.objects.get(name='Lassi')
        default_address = Address.objects.get(is_default=True)
        student_hostel = Hostel.objects.get(id=1)

        order_data = {
            'student': student_user,
            'meal_type': lunch_meal,
            'hostel': student_hostel,
            'delivery_address': default_address,
            'delivery_type': 'hub',
            'delivery_fee': 5.00,
            'total_amount': 85.00,
            'status': 'preparing',
            'order_id': 'ORD001',
            'estimated_delivery_time': None
        }

        order, created = Order.objects.get_or_create(
            student=student_user,
            meal_type=lunch_meal,
            defaults=order_data
        )
        if created:
            self.stdout.write(f'Created order: {order.order_id}')
            
            # Add order items
            OrderItem.objects.create(order=order, menu_item=dal_rice, quantity=1)
            OrderItem.objects.create(order=order, menu_item=roti, quantity=2)
            
            # Add order extras
            OrderExtra.objects.create(order=order, extra_item=lassi, quantity=1, price=lassi.price)

        # Create Wallet Transactions
        wallet = Wallet.objects.get(user=student_user)
        transactions = [
            {'user': student_user, 'transaction_type': 'credit', 'amount': 500.00, 'description': 'Initial deposit', 'status': 'completed'},
            {'user': student_user, 'transaction_type': 'debit', 'amount': 85.00, 'description': 'Order payment', 'status': 'completed'},
            {'user': student_user, 'transaction_type': 'credit', 'amount': 200.00, 'description': 'Added money', 'status': 'completed'},
        ]

        for trans_data in transactions:
            transaction, created = Transaction.objects.get_or_create(
                user=trans_data['user'],
                description=trans_data['description'],
                defaults=trans_data
            )
            if created:
                self.stdout.write(f'Created transaction: {transaction.description}')

        # Update wallet balance
        wallet.balance = 615.00  # 500 - 85 + 200
        wallet.save()

        # Create Notifications
        notifications = [
            {'user': student_user, 'notification_type': 'order', 'title': 'Order Confirmed', 'message': 'Your lunch order has been confirmed and is being prepared.', 'is_read': False},
            {'user': student_user, 'notification_type': 'payment', 'title': 'Payment Successful', 'message': 'Payment of ₹85 has been deducted from your wallet.', 'is_read': True},
            {'user': student_user, 'notification_type': 'delivery', 'title': 'Order Ready', 'message': 'Your order is ready for pickup/delivery.', 'is_read': False},
        ]

        for notif_data in notifications:
            notification, created = Notification.objects.get_or_create(
                user=notif_data['user'],
                title=notif_data['title'],
                defaults=notif_data
            )
            if created:
                self.stdout.write(f'Created notification: {notification.title}')

        self.stdout.write(self.style.SUCCESS('Successfully populated sample data!'))
        self.stdout.write('Sample login credentials:')
        self.stdout.write('Student: student1@example.com / password123')
        self.stdout.write('Student: student2@example.com / password123')
        self.stdout.write('Mess Worker: mess1@example.com / password123')
        self.stdout.write('Delivery Partner: delivery1@example.com / password123')