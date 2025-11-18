from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apnadabba.models import *
from datetime import time
from decimal import Decimal

User = get_user_model()

class Command(BaseCommand):
    help = 'Create sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')
        
        # Create Hostels
        hostel1, _ = Hostel.objects.get_or_create(
            code='H1',
            defaults={'name': 'Hostel 1', 'address': 'Campus Block A', 'is_active': True}
        )
        hostel2, _ = Hostel.objects.get_or_create(
            code='H2', 
            defaults={'name': 'Hostel 2', 'address': 'Campus Block B', 'is_active': True}
        )
        
        # Create Meal Types
        breakfast, _ = MealType.objects.get_or_create(
            name='breakfast',
            defaults={'icon': '🍳', 'start_time': time(7, 0), 'end_time': time(10, 0)}
        )
        lunch, _ = MealType.objects.get_or_create(
            name='lunch',
            defaults={'icon': '🍛', 'start_time': time(12, 0), 'end_time': time(15, 0)}
        )
        
        # Create Users
        student1, created = User.objects.get_or_create(
            username='student1@example.com',
            defaults={
                'email': 'student1@example.com',
                'first_name': 'Rahul',
                'last_name': 'Kumar',
                'phone': '9876543210',
                'user_type': 'student'
            }
        )
        if created:
            student1.set_password('password123')
            student1.save()
            
            # Create student profile
            StudentProfile.objects.create(
                user=student1,
                roll_number='CS21B001',
                hostel=hostel1,
                room_number='A-101'
            )
            
            # Create wallet
            Wallet.objects.create(user=student1, balance=Decimal('500.00'))
            
        mess_worker, created = User.objects.get_or_create(
            username='mess1@example.com',
            defaults={
                'email': 'mess1@example.com',
                'first_name': 'Suresh',
                'last_name': 'Patel',
                'phone': '9876543212',
                'user_type': 'mess_worker'
            }
        )
        if created:
            mess_worker.set_password('password123')
            mess_worker.save()
            
            # Create mess worker profile
            MessWorkerProfile.objects.create(
                user=mess_worker,
                employee_id='EMP001',
                hostel=hostel1,
                shift_start=time(6, 0),
                shift_end=time(14, 0)
            )
        
        # Create Menu Items
        dal_rice, _ = MenuItem.objects.get_or_create(
            name='Dal Rice',
            meal_type=lunch,
            hostel=hostel1,
            defaults={'is_available': True, 'created_by': mess_worker}
        )
        
        roti, _ = MenuItem.objects.get_or_create(
            name='Roti',
            meal_type=lunch,
            hostel=hostel1,
            defaults={'is_available': True, 'created_by': mess_worker}
        )
        
        # Create Extra Items
        lassi, _ = ExtraItem.objects.get_or_create(
            name='Lassi',
            hostel=hostel1,
            defaults={'price': Decimal('15.00'), 'is_available': True, 'created_by': mess_worker}
        )
        
        # Create Address
        address, _ = Address.objects.get_or_create(
            user=student1,
            name='Room A-101',
            defaults={
                'full_address': 'Hostel 1, Block A, Room 101',
                'hub_supported': True,
                'is_default': True
            }
        )
        
        self.stdout.write(self.style.SUCCESS('Sample data created successfully!'))
        self.stdout.write('Login credentials:')
        self.stdout.write('Student: student1@example.com / password123')
        self.stdout.write('Mess Worker: mess1@example.com / password123')