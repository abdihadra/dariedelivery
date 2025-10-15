from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Customer, DeliverySpot, Product, Supplier, Order, OrderItem, Purchase




class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'phone', 'first_name', 'last_name', 'password1','photo')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'password1': forms.PasswordInput(attrs={'class': 'form-control'}),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove the password2 field entirely
        del self.fields['password2']
        # Remove the password validation help text
        self.fields['password1'].help_text = None

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'customer'
        if commit:
            user.save()
        return user
# forms.py - Update your CustomerForm
class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['customer_type', 'woreda', 'house_number','delivery_spot',
                 'family_size', 'tin','license_number', 'field_of_work', 
                 'latitude', 'longitude', 'nfc_id']
        widgets = {
            'customer_type': forms.Select(attrs={'class': 'form-control', 'required': True}),
            'woreda': forms.Select(attrs={'class': 'form-control', 'required': True}),
            'house_number': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
            
            'delivery_spot': forms.Select(attrs={'class': 'form-control', 'required': True}),
            'family_size': forms.NumberInput(attrs={'class': 'form-control'}),
            'tin': forms.TextInput(attrs={'class': 'form-control'}),           
            'license_number': forms.TextInput(attrs={'class': 'form-control'}),
            'field_of_work': forms.TextInput(attrs={'class': 'form-control'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'nfc_id': forms.TextInput(attrs={'class': 'form-control', 'required': True}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make fields not required if they can be blank in model
        self.fields['family_size'].required = False
        self.fields['tin'].required = False
        self.fields['license_number'].required = False
        self.fields['field_of_work'].required = False

class DeliverySpotForm(forms.ModelForm):
    class Meta:
        model = DeliverySpot
        fields = '__all__'
        exclude = ['user']

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = '__all__'

class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = '__all__'

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['customer', 'delivery_spot', 'deadline']

class OrderItemForm(forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = ['product', 'quantity']

class PurchaseForm(forms.ModelForm):
    class Meta:
        model = Purchase
        fields = ['supplier', 'product', 'quantity', 'unit_price', 'delivery_spot']