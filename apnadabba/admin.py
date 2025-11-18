from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    User, Hostel, StudentProfile, MessWorkerProfile, DeliveryPartnerProfile,
    MealType, MenuItem, ExtraItem, Address, Order, OrderItem, OrderExtra,
    Wallet, Transaction, Notification, Favorite, DeliveryRequest, MenuAnalytics
)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'user_type', 'phone', 'is_verified', 'is_active')
    list_filter = ('user_type', 'is_verified', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'phone')
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('user_type', 'phone', 'is_verified')}),
    )


@admin.register(Hostel)
class HostelAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'code')


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'roll_number', 'hostel', 'room_number')
    list_filter = ('hostel',)
    search_fields = ('user__username', 'roll_number')


@admin.register(MessWorkerProfile)
class MessWorkerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'employee_id', 'hostel', 'shift_start', 'shift_end')
    list_filter = ('hostel',)
    search_fields = ('user__username', 'employee_id')


@admin.register(DeliveryPartnerProfile)
class DeliveryPartnerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'partner_id', 'vehicle_type', 'is_available')
    list_filter = ('is_available', 'vehicle_type')
    search_fields = ('user__username', 'partner_id')


@admin.register(MealType)
class MealTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon', 'start_time', 'end_time')
    ordering = ('start_time',)


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'meal_type', 'hostel', 'is_available', 'created_at')
    list_filter = ('meal_type', 'hostel', 'is_available')
    search_fields = ('name',)


@admin.register(ExtraItem)
class ExtraItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'hostel', 'is_available')
    list_filter = ('hostel', 'is_available')
    search_fields = ('name',)


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'name', 'hub_supported', 'is_default')
    list_filter = ('hub_supported', 'is_default')
    search_fields = ('user__username', 'name')


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


class OrderExtraInline(admin.TabularInline):
    model = OrderExtra
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'student', 'meal_type', 'status', 'total_amount', 'created_at')
    list_filter = ('status', 'meal_type', 'delivery_type', 'created_at')
    search_fields = ('order_id', 'student__username')
    inlines = [OrderItemInline, OrderExtraInline]
    readonly_fields = ('order_id', 'created_at', 'updated_at')


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ('user', 'balance', 'tiffin_deposit', 'refundable_amount', 'updated_at')
    search_fields = ('user__username',)
    readonly_fields = ('updated_at',)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'transaction_type', 'amount', 'status', 'created_at')
    list_filter = ('transaction_type', 'status', 'created_at')
    search_fields = ('user__username', 'description')
    readonly_fields = ('created_at',)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'title', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('user__username', 'title')
    readonly_fields = ('created_at',)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'menu_item', 'created_at')
    search_fields = ('user__username', 'menu_item__name')
    readonly_fields = ('created_at',)


@admin.register(DeliveryRequest)
class DeliveryRequestAdmin(admin.ModelAdmin):
    list_display = ('order', 'delivery_partner', 'status', 'delivery_fee', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('order__order_id', 'delivery_partner__username')
    readonly_fields = ('created_at',)


@admin.register(MenuAnalytics)
class MenuAnalyticsAdmin(admin.ModelAdmin):
    list_display = ('menu_item', 'date', 'orders_count', 'estimated_wastage_percent')
    list_filter = ('date', 'menu_item__meal_type')
    search_fields = ('menu_item__name',)
    date_hierarchy = 'date'
