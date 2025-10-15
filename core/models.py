from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
import uuid

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('woreda', 'Woreda'),
        ('agent', 'Delivery Spot Agent'),
        ('customer', 'Customer'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=15)
    photo = models.ImageField(upload_to='profiles/', null=True, blank=True)
    
    def __str__(self):
        return f"{self.username} ({self.role})"

class Woreda(models.Model):
    name = models.CharField(max_length=100)
    sub_city = models.CharField(max_length=100)
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='woreda_profile')
    
    def __str__(self):
        return self.name

class DeliverySpot(models.Model):

    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    sub_city = models.CharField(max_length=100)
    woreda = models.ForeignKey(Woreda, on_delete=models.CASCADE)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='agent_profile')
    
    def __str__(self):
        return self.name

class Customer(models.Model):
    CUSTOMER_TYPES = (
        ('household', 'Household'),
        ('service_provider', 'Service Provider'),
    )

    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='customer_profile')
    customer_type = models.CharField(max_length=20, choices=CUSTOMER_TYPES)
    sub_city = models.CharField(max_length=100)
    woreda = models.ForeignKey(Woreda, on_delete=models.CASCADE)
    house_number = models.CharField(max_length=50)
    delivery_spot = models.ForeignKey(DeliverySpot, on_delete=models.CASCADE)
    family_size = models.PositiveIntegerField(null=True, blank=True)
    tin = models.CharField(max_length=50, null=True, blank=True)
    license_number = models.CharField(max_length=50, null=True, blank=True)
    field_of_work = models.CharField(max_length=100, null=True, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    nfc_id = models.CharField(max_length=100, unique=True)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.customer_type}"

class Supplier(models.Model):
    name = models.CharField(max_length=100)
    contact_person = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    address = models.TextField()
    
    def __str__(self):
        return self.name

class Product(models.Model):
    UNIT_CHOICES = (
        ('kg', 'Kilogram'),
        ('ltr', 'Liter'),
        ('pcs', 'Pieces'),
        ('bag', 'Bag'),
    )
    
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.name} ({self.unit})"

class Purchase(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    purchase_date = models.DateTimeField(auto_now_add=True)
    delivery_spot = models.ForeignKey(DeliverySpot, on_delete=models.CASCADE)
    
    def save(self, *args, **kwargs):
        self.total_amount = self.quantity * self.unit_price
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Purchase #{self.id} - {self.product.name}"

class Stock(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    delivery_spot = models.ForeignKey(DeliverySpot, on_delete=models.CASCADE)
    quantity = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(0)],
        default=0  # Add default value
    )
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('product', 'delivery_spot')
    
    def __str__(self):
        return f"{self.product.name} at {self.delivery_spot.name} - {self.quantity}"
class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('assigned', 'Assigned to Agent'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    )
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    delivery_spot = models.ForeignKey(DeliverySpot, on_delete=models.CASCADE)
    items = models.ManyToManyField(Product, through='OrderItem')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    deadline = models.DateTimeField()
    delivered_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Order #{self.id} - {self.customer}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

class Transaction(models.Model):
    TRANSACTION_TYPES = (
        ('order', 'Order Sale'),
        ('purchase', 'Stock Purchase'),
    )
    
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True)
    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    timestamp = models.DateTimeField(auto_now_add=True)
    delivery_spot = models.ForeignKey(DeliverySpot, on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.transaction_type} - {self.amount}"