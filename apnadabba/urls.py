from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    
    # Master data
    path('hostels/', views.HostelListView.as_view(), name='hostel-list'),
    path('meal-types/', views.MealTypeListView.as_view(), name='meal-type-list'),
    path('menu-items/', views.MenuItemListView.as_view(), name='menu-item-list'),
    path('extra-items/', views.ExtraItemListView.as_view(), name='extra-item-list'),
    
    # Addresses
    path('addresses/', views.AddressListCreateView.as_view(), name='address-list-create'),
    
    # Orders
    path('orders/', views.OrderListCreateView.as_view(), name='order-list-create'),
    path('orders/mess/', views.mess_orders, name='mess-orders'),
    path('orders/<int:order_id>/status/', views.update_order_status, name='update-order-status'),
    
    # Wallet & Transactions
    path('wallet/', views.WalletView.as_view(), name='wallet'),
    path('wallet/add-money/', views.add_money, name='add-money'),
    path('transactions/', views.TransactionListView.as_view(), name='transaction-list'),
    
    # Notifications
    path('notifications/', views.NotificationListView.as_view(), name='notification-list'),
    path('notifications/<int:notification_id>/read/', views.mark_notification_read, name='mark-notification-read'),
    
    # Favorites
    path('favorites/', views.FavoriteListCreateView.as_view(), name='favorite-list-create'),
    
    # Delivery
    path('delivery-requests/', views.DeliveryRequestListView.as_view(), name='delivery-request-list'),
    path('delivery-requests/<int:delivery_id>/status/', views.update_delivery_status, name='update-delivery-status'),
    
    # Profiles
    path('profile/student/', views.StudentProfileView.as_view(), name='student-profile'),
    path('profile/mess-worker/', views.MessWorkerProfileView.as_view(), name='mess-worker-profile'),
    path('profile/delivery-partner/', views.DeliveryPartnerProfileView.as_view(), name='delivery-partner-profile'),
    
    # Analytics
    path('analytics/menu/', views.menu_analytics, name='menu-analytics'),
    path('analytics/orders/', views.order_analytics, name='order-analytics'),
    path('analytics/delivery/', views.delivery_analytics, name='delivery-analytics'),
    
    # Search
    path('search/', views.global_search, name='global-search'),
    path('search/menu-items/', views.search_menu_items, name='search-menu-items'),
    path('search/orders/', views.search_orders, name='search-orders'),
    
    # Feedback
    path('feedbacks/', views.FeedbackListCreateView.as_view(), name='feedback-list-create'),
]