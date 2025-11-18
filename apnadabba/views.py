from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import login
from django.utils import timezone
from django.db.models import Q
from decimal import Decimal
import uuid
from .models import *
from .serializers import *


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user': UserSerializer(user).data
        })
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class HostelListView(generics.ListAPIView):
    queryset = Hostel.objects.filter(is_active=True)
    serializer_class = HostelSerializer
    permission_classes = [permissions.AllowAny]


class MealTypeListView(generics.ListAPIView):
    queryset = MealType.objects.all()
    serializer_class = MealTypeSerializer
    permission_classes = [permissions.IsAuthenticated]


class MenuItemListView(generics.ListAPIView):
    serializer_class = MenuItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        meal_type = self.request.query_params.get('meal_type')
        hostel = self.request.query_params.get('hostel')
        queryset = MenuItem.objects.filter(is_available=True)
        if meal_type:
            queryset = queryset.filter(meal_type__name=meal_type)
        if hostel:
            queryset = queryset.filter(hostel_id=hostel)
        return queryset


class ExtraItemListView(generics.ListAPIView):
    serializer_class = ExtraItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        hostel = self.request.query_params.get('hostel')
        queryset = ExtraItem.objects.filter(is_available=True)
        if hostel:
            queryset = queryset.filter(hostel_id=hostel)
        return queryset


class AddressListCreateView(generics.ListCreateAPIView):
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class OrderListCreateView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'student':
            return Order.objects.filter(student=user).order_by('-created_at')
        elif user.user_type == 'mess_worker':
            try:
                return Order.objects.filter(hostel=user.mess_worker_profile.hostel).order_by('-created_at')
            except MessWorkerProfile.DoesNotExist:
                return Order.objects.none()
        elif user.user_type == 'delivery_partner':
            return Order.objects.filter(delivery_type='hand', status__in=['ready', 'out_for_delivery']).order_by('-created_at')
        return Order.objects.none()

    def create(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            
            # Create order
            order = Order.objects.create(
                order_id=f"ORD{uuid.uuid4().hex[:6].upper()}",
                student=request.user,
                meal_type_id=data['meal_type_id'],
                hostel=request.user.student_profile.hostel,
                delivery_address_id=data['delivery_address_id'],
                delivery_type=data['delivery_type'],
                delivery_fee=Decimal('5.00') if data['delivery_type'] == 'hub' else Decimal('10.00'),
                total_amount=Decimal('0.00')  # Will calculate below
            )
            
            total = Decimal('0.00')
            
            # Add items
            for item_data in data['items']:
                OrderItem.objects.create(
                    order=order,
                    menu_item_id=item_data['menu_item_id'],
                    quantity=item_data['quantity']
                )
            
            # Add extras
            for extra_data in data.get('extras', []):
                extra_item = ExtraItem.objects.get(id=extra_data['extra_item_id'])
                OrderExtra.objects.create(
                    order=order,
                    extra_item=extra_item,
                    quantity=extra_data['quantity'],
                    price=extra_item.price
                )
                total += extra_item.price * extra_data['quantity']
            
            order.total_amount = total + order.delivery_fee
            order.save()
            
            return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def mess_orders(request):
    if request.user.user_type != 'mess_worker':
        return Response({'error': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
    
    # Return all orders for now, can be filtered by hostel later
    orders = Order.objects.all().order_by('-created_at')
    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)


@api_view(['PATCH'])
@permission_classes([permissions.IsAuthenticated])
def update_order_status(request, order_id):
    try:
        order = Order.objects.get(id=order_id)
        new_status = request.data.get('status')
        
        if request.user.user_type == 'mess_worker' and new_status in ['accepted', 'preparing', 'ready']:
            order.status = new_status
            order.mess_worker = request.user
            order.save()
        elif request.user.user_type == 'delivery_partner' and new_status in ['out_for_delivery', 'delivered']:
            order.status = new_status
            order.delivery_partner = request.user
            if new_status == 'delivered':
                order.actual_delivery_time = timezone.now()
            order.save()
        
        return Response(OrderSerializer(order).data)
    except Order.DoesNotExist:
        return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)


class WalletView(generics.RetrieveAPIView):
    serializer_class = WalletSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        wallet, created = Wallet.objects.get_or_create(user=self.request.user)
        return wallet


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def add_money(request):
    amount = Decimal(request.data.get('amount', '0'))
    if amount > 0:
        wallet = request.user.wallet
        wallet.balance += amount
        wallet.save()
        
        Transaction.objects.create(
            user=request.user,
            transaction_type='credit',
            amount=amount,
            description='Wallet Top-up',
            status='completed'
        )
        
        return Response(WalletSerializer(wallet).data)
    return Response({'error': 'Invalid amount'}, status=status.HTTP_400_BAD_REQUEST)


class TransactionListView(generics.ListAPIView):
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user).order_by('-created_at')


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)


@api_view(['PATCH'])
@permission_classes([permissions.IsAuthenticated])
def mark_notification_read(request, notification_id):
    try:
        notification = Notification.objects.get(id=notification_id, user=request.user)
        notification.is_read = True
        notification.save()
        return Response({'status': 'marked as read'})
    except Notification.DoesNotExist:
        return Response({'error': 'Notification not found'}, status=status.HTTP_404_NOT_FOUND)


class FavoriteListCreateView(generics.ListCreateAPIView):
    serializer_class = FavoriteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class DeliveryRequestListView(generics.ListAPIView):
    serializer_class = DeliveryRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.user_type == 'delivery_partner':
            return DeliveryRequest.objects.filter(
                Q(delivery_partner=self.request.user) | Q(status='pending')
            ).order_by('-created_at')
        return DeliveryRequest.objects.none()


@api_view(['PATCH'])
@permission_classes([permissions.IsAuthenticated])
def update_delivery_status(request, delivery_id):
    try:
        delivery = DeliveryRequest.objects.get(id=delivery_id)
        new_status = request.data.get('status')
        
        if request.user.user_type == 'delivery_partner':
            if new_status == 'accepted':
                delivery.delivery_partner = request.user
                delivery.accepted_at = timezone.now()
            elif new_status == 'pickup':
                delivery.pickup_at = timezone.now()
            elif new_status == 'delivered':
                delivery.delivered_at = timezone.now()
            
            delivery.status = new_status
            delivery.save()
        
        return Response(DeliveryRequestSerializer(delivery).data)
    except DeliveryRequest.DoesNotExist:
        return Response({'error': 'Delivery request not found'}, status=status.HTTP_404_NOT_FOUND)


class StudentProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = StudentProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.student_profile


class MessWorkerProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = MessWorkerProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        try:
            return self.request.user.mess_worker_profile
        except MessWorkerProfile.DoesNotExist:
            # Return user data if no profile exists
            return self.request.user
    
    def retrieve(self, request, *args, **kwargs):
        try:
            profile = self.request.user.mess_worker_profile
            serializer = self.get_serializer(profile)
            return Response(serializer.data)
        except MessWorkerProfile.DoesNotExist:
            # Return basic user data if no profile exists
            user_data = {
                'id': request.user.id,
                'username': request.user.username,
                'email': request.user.email,
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
                'phone_number': request.user.phone,
                'user_type': request.user.user_type,
                'hostel': None
            }
            return Response(user_data)


class DeliveryPartnerProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = DeliveryPartnerProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.delivery_partner_profile


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def menu_analytics(request):
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    
    queryset = MenuAnalytics.objects.all()
    if start_date:
        queryset = queryset.filter(date__gte=start_date)
    if end_date:
        queryset = queryset.filter(date__lte=end_date)
    
    if request.user.user_type == 'mess_worker':
        try:
            queryset = queryset.filter(menu_item__hostel=request.user.mess_worker_profile.hostel)
        except MessWorkerProfile.DoesNotExist:
            pass
    
    serializer = MenuAnalyticsSerializer(queryset, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def order_analytics(request):
    from django.db.models import Count, Sum, Avg
    
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    
    queryset = Order.objects.all()
    if start_date:
        queryset = queryset.filter(created_at__date__gte=start_date)
    if end_date:
        queryset = queryset.filter(created_at__date__lte=end_date)
    
    if request.user.user_type == 'mess_worker':
        try:
            queryset = queryset.filter(hostel=request.user.mess_worker_profile.hostel)
        except MessWorkerProfile.DoesNotExist:
            pass
    
    analytics = queryset.aggregate(
        total_orders=Count('id'),
        pending_orders=Count('id', filter=Q(status='pending')),
        completed_orders=Count('id', filter=Q(status='delivered')),
        cancelled_orders=Count('id', filter=Q(status='cancelled')),
        total_revenue=Sum('total_amount'),
        average_order_value=Avg('total_amount')
    )
    
    return Response(analytics)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def delivery_analytics(request):
    from django.db.models import Count, Avg
    
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    
    queryset = DeliveryRequest.objects.all()
    if start_date:
        queryset = queryset.filter(created_at__date__gte=start_date)
    if end_date:
        queryset = queryset.filter(created_at__date__lte=end_date)
    
    if request.user.user_type == 'delivery_partner':
        queryset = queryset.filter(delivery_partner=request.user)
    
    analytics = queryset.aggregate(
        total_deliveries=Count('id'),
        pending_deliveries=Count('id', filter=Q(status='pending')),
        completed_deliveries=Count('id', filter=Q(status='delivered'))
    )
    
    return Response(analytics)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def search_menu_items(request):
    query = request.query_params.get('q', '')
    meal_type = request.query_params.get('meal_type')
    hostel = request.query_params.get('hostel')
    
    queryset = MenuItem.objects.filter(is_available=True)
    
    if query:
        queryset = queryset.filter(name__icontains=query)
    if meal_type:
        queryset = queryset.filter(meal_type__name=meal_type)
    if hostel:
        queryset = queryset.filter(hostel_id=hostel)
    
    serializer = MenuItemSerializer(queryset, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def search_orders(request):
    query = request.query_params.get('q', '')
    status = request.query_params.get('status')
    
    user = request.user
    if user.user_type == 'student':
        queryset = Order.objects.filter(student=user)
    elif user.user_type == 'mess_worker':
        try:
            queryset = Order.objects.filter(hostel=user.mess_worker_profile.hostel)
        except MessWorkerProfile.DoesNotExist:
            queryset = Order.objects.all()
    elif user.user_type == 'delivery_partner':
        queryset = Order.objects.filter(delivery_partner=user)
    else:
        queryset = Order.objects.none()
    
    if query:
        queryset = queryset.filter(order_id__icontains=query)
    if status:
        queryset = queryset.filter(status=status)
    
    serializer = OrderSerializer(queryset, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def global_search(request):
    query = request.query_params.get('q', '')
    
    menu_items = MenuItem.objects.filter(name__icontains=query, is_available=True)[:5]
    
    user = request.user
    if user.user_type == 'student':
        orders = Order.objects.filter(student=user, order_id__icontains=query)[:5]
    elif user.user_type == 'mess_worker':
        try:
            orders = Order.objects.filter(hostel=user.mess_worker_profile.hostel, order_id__icontains=query)[:5]
        except MessWorkerProfile.DoesNotExist:
            orders = Order.objects.filter(order_id__icontains=query)[:5]
    else:
        orders = Order.objects.none()
    
    return Response({
        'menu_items': MenuItemSerializer(menu_items, many=True).data,
        'orders': OrderSerializer(orders, many=True).data
    })


class FeedbackListCreateView(generics.ListCreateAPIView):
    serializer_class = FeedbackSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        order_id = self.request.query_params.get('order_id')
        queryset = Feedback.objects.filter(user=self.request.user)
        if order_id:
            queryset = queryset.filter(order__order_id=order_id)
        return queryset.order_by('-created_at')
