from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal


class User(AbstractUser):
    USER_TYPES = [
        ('student', 'Student'),
        ('mess_worker', 'Mess Worker'),
        ('delivery_partner', 'Delivery Partner'),
    ]
    
    user_type = models.CharField(max_length=20, choices=USER_TYPES)
    phone = models.CharField(max_length=15, unique=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Hostel(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    address = models.TextField()
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    roll_number = models.CharField(max_length=20, unique=True)
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE)
    room_number = models.CharField(max_length=10)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.roll_number}"


class MessWorkerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='mess_worker_profile')
    employee_id = models.CharField(max_length=20, unique=True)
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE)
    shift_start = models.TimeField()
    shift_end = models.TimeField()
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.employee_id}"


class DeliveryPartnerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='delivery_partner_profile')
    partner_id = models.CharField(max_length=20, unique=True)
    vehicle_type = models.CharField(max_length=50)
    vehicle_number = models.CharField(max_length=20)
    is_available = models.BooleanField(default=True)
    current_location = models.CharField(max_length=200, blank=True)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.partner_id}"


class MealType(models.Model):
    MEAL_CHOICES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('snacks', 'Snacks'),
        ('dinner', 'Dinner'),
    ]
    
    name = models.CharField(max_length=20, choices=MEAL_CHOICES, unique=True)
    icon = models.CharField(max_length=10)
    start_time = models.TimeField()
    end_time = models.TimeField()
    
    def __str__(self):
        return self.get_name_display()


class MenuItem(models.Model):
    name = models.CharField(max_length=100)
    meal_type = models.ForeignKey(MealType, on_delete=models.CASCADE, related_name='items')
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE)
    is_available = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['name', 'meal_type', 'hostel']
    
    def __str__(self):
        return f"{self.name} - {self.meal_type.name} - {self.hostel.name}"


class ExtraItem(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE)
    is_available = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['name', 'hostel']
    
    def __str__(self):
        return f"{self.name} - ₹{self.price}"


class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    name = models.CharField(max_length=100)  # LHC, SOM, Library, etc.
    full_address = models.TextField()
    hub_supported = models.BooleanField(default=False)
    is_default = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.user.username} - {self.name}"


class Order(models.Model):
    ORDER_STATUS = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('preparing', 'Preparing'),
        ('ready', 'Ready'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    DELIVERY_TYPE = [
        ('hub', 'Hub Delivery'),
        ('hand', 'Hand-on Delivery'),
    ]
    
    order_id = models.CharField(max_length=20, unique=True)
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    meal_type = models.ForeignKey(MealType, on_delete=models.CASCADE)
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE)
    delivery_address = models.ForeignKey(Address, on_delete=models.CASCADE)
    delivery_type = models.CharField(max_length=10, choices=DELIVERY_TYPE)
    delivery_fee = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal('5.00'))
    total_amount = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='pending')
    mess_worker = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='handled_orders')
    delivery_partner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='delivered_orders')
    estimated_delivery_time = models.DateTimeField(null=True, blank=True)
    actual_delivery_time = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Order {self.order_id} - {self.student.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    
    def __str__(self):
        return f"{self.order.order_id} - {self.menu_item.name} x{self.quantity}"


class OrderExtra(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='extras')
    extra_item = models.ForeignKey(ExtraItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    
    def __str__(self):
        return f"{self.order.order_id} - {self.extra_item.name} x{self.quantity}"


class Wallet(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='wallet')
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    tiffin_deposit = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    refundable_amount = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - ₹{self.balance}"


class Transaction(models.Model):
    TRANSACTION_TYPE = [
        ('credit', 'Credit'),
        ('debit', 'Debit'),
    ]
    
    TRANSACTION_STATUS = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPE)
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    description = models.CharField(max_length=200)
    status = models.CharField(max_length=10, choices=TRANSACTION_STATUS, default='pending')
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.transaction_type} ₹{self.amount}"


class Notification(models.Model):
    NOTIFICATION_TYPE = [
        ('order', 'Order'),
        ('favorite', 'Favorite'),
        ('payment', 'Payment'),
        ('delivery', 'Delivery'),
        ('refund', 'Refund'),
        ('general', 'General'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPE)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.title}"


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'menu_item']
    
    def __str__(self):
        return f"{self.user.username} - {self.menu_item.name}"


class DeliveryRequest(models.Model):
    REQUEST_STATUS = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('pickup', 'Pickup'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='delivery_request')
    delivery_partner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='delivery_requests')
    pickup_location = models.CharField(max_length=200)
    delivery_location = models.CharField(max_length=200)
    delivery_fee = models.DecimalField(max_digits=6, decimal_places=2)
    status = models.CharField(max_length=20, choices=REQUEST_STATUS, default='pending')
    accepted_at = models.DateTimeField(null=True, blank=True)
    pickup_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Delivery {self.order.order_id} - {self.status}"


class MenuAnalytics(models.Model):
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE, related_name='analytics')
    date = models.DateField()
    orders_count = models.PositiveIntegerField(default=0)
    estimated_wastage_percent = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0.00'), validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))])
    
    class Meta:
        unique_together = ['menu_item', 'date']
    
    def __str__(self):
        return f"{self.menu_item.name} - {self.date} - {self.orders_count} orders"


class Feedback(models.Model):
    FEEDBACK_TYPE = [
        ('food', 'Food Quality'),
        ('delivery', 'Delivery Service'),
        ('service', 'Overall Service'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='feedbacks')
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='feedbacks')
    rating = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True)
    feedback_type = models.CharField(max_length=20, choices=FEEDBACK_TYPE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'order', 'feedback_type']
    
    def __str__(self):
        return f"{self.user.username} - {self.order.order_id} - {self.rating}★"
