from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Customer, DeliverySpot, Woreda, Product, Supplier, Order, OrderItem, Purchase, Stock, Transaction

# Register your custom user model
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'phone', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser')
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('role', 'phone', 'photo')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Custom Fields', {'fields': ('role', 'phone', 'photo')}),
    )

# Register other models
@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('user', 'customer_type', 'sub_city', 'woreda', 'delivery_spot', 'nfc_id')
    list_filter = ('customer_type', 'woreda', 'delivery_spot')

@admin.register(DeliverySpot)
class DeliverySpotAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'sub_city', 'woreda', 'user')
    list_filter = ('woreda', 'sub_city')

@admin.register(Woreda)
class WoredaAdmin(admin.ModelAdmin):
    list_display = ('name', 'sub_city', 'user')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'unit', 'is_active')
    list_filter = ('unit', 'is_active')

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact_person', 'phone', 'email')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'delivery_spot', 'total_amount', 'status', 'created_at')
    list_filter = ('status', 'delivery_spot')

@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ('id', 'supplier', 'product', 'quantity', 'total_amount', 'delivery_spot')

@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ('product', 'delivery_spot', 'quantity', 'last_updated')

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'transaction_type', 'amount', 'delivery_spot', 'timestamp')
    list_filter = ('transaction_type', 'delivery_spot')