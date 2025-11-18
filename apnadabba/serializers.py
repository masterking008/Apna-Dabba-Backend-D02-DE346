from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import *


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'user_type', 'phone', 'is_verified']
        read_only_fields = ['id', 'is_verified']


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()
    user_type = serializers.ChoiceField(choices=User.USER_TYPES)

    def validate(self, data):
        user = authenticate(username=data['username'], password=data['password'])
        if user and user.user_type == data['user_type']:
            data['user'] = user
            return data
        raise serializers.ValidationError("Invalid credentials")


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    roll_number = serializers.CharField(required=False)
    hostel_id = serializers.IntegerField(required=False)
    room_number = serializers.CharField(required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'first_name', 'last_name', 'user_type', 'phone', 'roll_number', 'hostel_id', 'room_number']

    def create(self, validated_data):
        profile_data = {}
        if validated_data['user_type'] == 'student':
            profile_data = {
                'roll_number': validated_data.pop('roll_number', ''),
                'hostel_id': validated_data.pop('hostel_id', None),
                'room_number': validated_data.pop('room_number', '')
            }
        
        user = User.objects.create_user(**validated_data)
        
        if user.user_type == 'student' and profile_data.get('hostel_id'):
            StudentProfile.objects.create(user=user, **profile_data)
        
        Wallet.objects.create(user=user)
        return user


class HostelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hostel
        fields = '__all__'


class MealTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = MealType
        fields = '__all__'


class MenuItemSerializer(serializers.ModelSerializer):
    meal_type = MealTypeSerializer(read_only=True)
    hostel = HostelSerializer(read_only=True)

    class Meta:
        model = MenuItem
        fields = ['id', 'name', 'meal_type', 'hostel', 'is_available']


class ExtraItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExtraItem
        fields = ['id', 'name', 'price', 'is_available']


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = '__all__'
        read_only_fields = ['user']


class OrderItemSerializer(serializers.ModelSerializer):
    menu_item = MenuItemSerializer(read_only=True)
    menu_item_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = OrderItem
        fields = ['menu_item', 'menu_item_id', 'quantity']


class OrderExtraSerializer(serializers.ModelSerializer):
    extra_item = ExtraItemSerializer(read_only=True)
    extra_item_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = OrderExtra
        fields = ['extra_item', 'extra_item_id', 'quantity', 'price']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    extras = OrderExtraSerializer(many=True, read_only=True)
    student = UserSerializer(read_only=True)
    user = UserSerializer(source='student', read_only=True)
    meal_type = MealTypeSerializer(read_only=True)
    delivery_address = AddressSerializer(read_only=True)
    hostel = serializers.CharField(source='hostel.name', read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'order_id', 'student', 'user', 'meal_type', 'delivery_address', 'delivery_type', 
                 'delivery_fee', 'total_amount', 'status', 'estimated_delivery_time', 'created_at', 'items', 'extras', 'hostel']
        read_only_fields = ['order_id', 'student', 'created_at']


class CreateOrderSerializer(serializers.Serializer):
    meal_type_id = serializers.IntegerField()
    delivery_address_id = serializers.IntegerField()
    delivery_type = serializers.ChoiceField(choices=Order.DELIVERY_TYPE)
    items = serializers.ListField(child=serializers.DictField())
    extras = serializers.ListField(child=serializers.DictField(), required=False)


class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wallet
        fields = ['balance', 'tiffin_deposit', 'refundable_amount', 'updated_at']


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ['id', 'transaction_type', 'amount', 'description', 'status', 'created_at']


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'notification_type', 'title', 'message', 'is_read', 'created_at']


class FavoriteSerializer(serializers.ModelSerializer):
    menu_item = MenuItemSerializer(read_only=True)

    class Meta:
        model = Favorite
        fields = ['id', 'menu_item', 'created_at']


class DeliveryRequestSerializer(serializers.ModelSerializer):
    order = OrderSerializer(read_only=True)

    class Meta:
        model = DeliveryRequest
        fields = ['id', 'order', 'pickup_location', 'delivery_location', 'delivery_fee', 'status', 'created_at']


class StudentProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    hostel = HostelSerializer(read_only=True)

    class Meta:
        model = StudentProfile
        fields = ['user', 'roll_number', 'hostel', 'room_number']
        read_only_fields = ['user', 'roll_number', 'hostel']


class MessWorkerProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    hostel = HostelSerializer(read_only=True)

    class Meta:
        model = MessWorkerProfile
        fields = ['user', 'employee_id', 'hostel', 'shift_start', 'shift_end']
        read_only_fields = ['user', 'employee_id', 'hostel']


class DeliveryPartnerProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = DeliveryPartnerProfile
        fields = ['user', 'partner_id', 'vehicle_type', 'vehicle_number', 'is_available', 'current_location']
        read_only_fields = ['user', 'partner_id']


class MenuAnalyticsSerializer(serializers.ModelSerializer):
    menu_item = MenuItemSerializer(read_only=True)

    class Meta:
        model = MenuAnalytics
        fields = ['menu_item', 'date', 'orders_count', 'estimated_wastage_percent']


class FeedbackSerializer(serializers.ModelSerializer):
    order = OrderSerializer(read_only=True)
    order_id = serializers.CharField(write_only=True)

    class Meta:
        model = Feedback
        fields = ['id', 'order', 'order_id', 'rating', 'comment', 'feedback_type', 'created_at']
        read_only_fields = ['id', 'created_at']

    def create(self, validated_data):
        order_id = validated_data.pop('order_id')
        order = Order.objects.get(order_id=order_id)
        validated_data['order'] = order
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)