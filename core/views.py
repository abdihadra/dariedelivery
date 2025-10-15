import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import datetime, timedelta
from django.core.paginator import Paginator
import requests
import csv
from .models import *
from .forms import *
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.template.loader import render_to_string
from django.db import transaction
from django.contrib import messages
from django.core.exceptions import ValidationError
from .models import Customer, CustomUser, DeliverySpot, Woreda
from .forms import CustomUserCreationForm, CustomerForm
from .decorators import admin_required


from .utils import send_geezsms  # We'll create this utility

# Authentication Views
def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Account created successfully! Welcome {user.username}!')
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'core/register.html', {'form': form})

def custom_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'core/login.html')

def custom_logout(request):
    logout(request)
    messages.success(request, 'You have been successfully logged out.')
    return redirect('login')

# Custom Decorators
def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "Please log in to access this page.")
            return redirect('login')
        if request.user.role != 'admin':
            messages.error(request, "You don't have permission to access the admin area.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper
def sms_test_page(request):
    """Simple page to test SMS"""
    return render(request, 'core/admin/sms_test.html')
@login_required
def test_sms(request):
    """Test SMS functionality"""
    # Test phone number - replace with your actual phone number
    test_phone = "0912611166"  # Use your phone number here
    test_message = "Test message from Django delivery app. This confirms SMS is working!"
    
    try:
        print(f"=== SMS TEST STARTED ===")
        print(f"Testing SMS to: {test_phone}")
        print(f"Message: {test_message}")
        
        success = send_geezsms(test_phone, test_message)
        
        print(f"=== SMS TEST RESULT ===")
        print(f"Success: {success}")
        
        return JsonResponse({
            'success': success,
            'message': f'SMS test {"succeeded" if success else "failed"} to {test_phone}',
            'test_phone': test_phone
        })
    except Exception as e:
        print(f"=== SMS TEST ERROR ===")
        print(f"Error: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'test_phone': test_phone
        })
def agent_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'agent':
            messages.error(request, "Access denied. Agent role required.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper

def woreda_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'woreda':
            messages.error(request, "Access denied. Woreda role required.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper

def customer_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'customer':
            messages.error(request, "Access denied. Customer role required.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper

# Utility Functions
def send_geezsms(phone_number, message):
    """
    Send SMS using GeezSMS API - CORRECT VERSION USING GET
    """
    try:
        print(f"=== GeezSMS API - CORRECT GET REQUEST ===")
        print(f"Original phone: {phone_number}")
        
        # Format phone number - MUST start with 2519
        phone_number = ''.join(filter(str.isdigit, phone_number))
        if phone_number.startswith('09') and len(phone_number) == 10:
            phone_number = '251' + phone_number[1:]
        
        # Ensure phone starts with 2519 as per documentation
        if not phone_number.startswith('2519'):
            print(f"❌ Phone must start with 2519, got: {phone_number}")
            return False
        
        print(f"Formatted phone: {phone_number}")
        print(f"Message length: {len(message)} characters")
        
        # Check message length (max 335 characters)
        if len(message) > 335:
            message = message[:332] + "..."
            print(f"Message truncated to 335 characters")
        
        # CORRECT API ENDPOINT - GET request with query parameters
        base_url = "https://api.geezsms.com/api/v1/sms/send"
        
        # Build query parameters
        params = {
            'token': 'M7bSvno1a97oclzj3AmzySDRoBIauTQw',
            'phone': phone_number,
            'msg': message,
            # 'shortcode_id': 'your_shortcode_id'  # Optional
        }
        
        print(f"✅ API URL: {base_url}")
        print(f"✅ Query Parameters:")
        for key, value in params.items():
            if key == 'token':
                print(f"   {key}: {value[:10]}...")
            else:
                print(f"   {key}: {value}")
        
        import requests
        print(f"🚀 Sending GET request...")
        
        response = requests.get(base_url, params=params, timeout=30)
        
        print(f"📡 Response Status: {response.status_code}")
        print(f"📡 Response Headers: {dict(response.headers)}")
        print(f"📡 Response Content: {response.text}")
        
        # According to documentation: "No response body" for success
        # A 200 status with empty response usually means success
        if response.status_code == 200:
            print(f"✅ SUCCESS - 200 status with no response body (as per documentation)")
            return True
        else:
            print(f"❌ FAILED - Status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"💥 Error: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return False
# Dashboard Views
@login_required
def dashboard(request):
    context = {}
    now = timezone.now()
    
    if request.user.role == 'admin':
        # Admin dashboard stats
        total_customers = Customer.objects.count()
        total_agents = DeliverySpot.objects.count()
        total_orders = Order.objects.count()
        total_revenue = Transaction.objects.filter(
            transaction_type='order'
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        recent_orders = Order.objects.select_related('customer__user', 'delivery_spot').order_by('-created_at')[:10]
        
        context.update({
            'total_customers': total_customers,
            'total_agents': total_agents,
            'total_orders': total_orders,
            'revenue': total_revenue,
            'recent_orders': recent_orders,
            'now': now,
        })
        
    elif request.user.role == 'woreda':
        woreda = get_object_or_404(Woreda, user=request.user)
        delivery_spots = DeliverySpot.objects.filter(woreda=woreda)
        
        total_orders = Order.objects.filter(
            delivery_spot__in=delivery_spots
        ).count()
        
        total_customers = Customer.objects.filter(
            woreda=woreda
        ).count()
        
        active_orders = Order.objects.filter(
            delivery_spot__in=delivery_spots,
            status='assigned'
        ).count()
        
        context.update({
            'woreda': woreda,
            'delivery_spots': delivery_spots,
            'total_orders': total_orders,
            'total_customers': total_customers,
            'active_orders': active_orders,
        })
        
    elif request.user.role == 'agent':
        try:
            agent = DeliverySpot.objects.get(user=request.user)
            
            pending_orders = Order.objects.filter(
                delivery_spot=agent, 
                status='assigned'
            ).count()
            
            today_orders = Order.objects.filter(
                delivery_spot=agent,
                created_at__date=timezone.now().date()
            ).count()
            
            total_customers = Customer.objects.filter(
                delivery_spot=agent
            ).count()
            
            recent_orders = Order.objects.filter(
                delivery_spot=agent
            ).select_related('customer__user').order_by('-created_at')[:10]
            
            context.update({
                'agent': agent,
                'pending_orders': pending_orders,
                'today_orders': today_orders,
                'total_customers': total_customers,
                'recent_orders': recent_orders,
                'now': now,
            })
        except DeliverySpot.DoesNotExist:
            messages.error(request, "Delivery spot profile not found.")
            return redirect('logout')
        
    elif request.user.role == 'customer':
        try:
            customer = Customer.objects.get(user=request.user)
            
            active_orders = Order.objects.filter(
                customer=customer
            ).exclude(status__in=['delivered', 'cancelled']).order_by('-created_at')
            
            order_history = Order.objects.filter(
                customer=customer
            ).order_by('-created_at')[:10]
            
            context.update({
                'customer': customer,
                'active_orders': active_orders,
                'order_history': order_history,
                'now': now,
            })
        except Customer.DoesNotExist:
            messages.error(request, "Customer profile not found.")
            return redirect('logout')
    
    return render(request, 'core/dashboard.html', context)

# Admin Management Views
@login_required
@admin_required
def product_management(request):
    products = Product.objects.all().order_by('name')
    
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product added successfully!')
            return redirect('product_management')
    else:
        form = ProductForm()
    
    return render(request, 'core/admin/product_management.html', {
        'products': products,
        'form': form
    })

@login_required
@admin_required
def supplier_management(request):
    suppliers = Supplier.objects.all().order_by('name')
    
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            supplier = form.save()
            messages.success(request, f'Supplier "{supplier.name}" added successfully!')
            return redirect('supplier_management')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = SupplierForm()
    
    return render(request, 'core/admin/supplier_management.html', {
        'suppliers': suppliers,
        'form': form
    })

@login_required
@admin_required
def edit_supplier(request, supplier_id):
    supplier = get_object_or_404(Supplier, id=supplier_id)
    
    if request.method == 'POST':
        # Handle form submission for editing
        name = request.POST.get('name')
        contact_person = request.POST.get('contact_person')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        address = request.POST.get('address')
        
        # Update supplier
        supplier.name = name
        supplier.contact_person = contact_person
        supplier.phone = phone
        supplier.email = email
        supplier.address = address
        supplier.save()
        
        messages.success(request, f'Supplier "{supplier.name}" updated successfully!')
        return redirect('supplier_management')
    
    # If not POST, redirect back to supplier management
    return redirect('supplier_management')

@login_required
@admin_required
def delete_supplier(request, supplier_id):
    supplier = get_object_or_404(Supplier, id=supplier_id)
    
    if request.method == 'POST':
        supplier_name = supplier.name
        supplier.delete()
        messages.success(request, f'Supplier "{supplier_name}" deleted successfully!')
        return redirect('supplier_management')
    
    # If not POST, redirect back
    return redirect('supplier_management')



@login_required
@admin_required
def order_management(request):
    orders = Order.objects.all().select_related('customer__user', 'delivery_spot').order_by('-created_at')
    products = Product.objects.filter(is_active=True)
    delivery_spots = DeliverySpot.objects.all().select_related('user')
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.status = 'assigned'
            order.save()
            
            # Your existing order creation logic here
            messages.success(request, 'Order created successfully!')
            return redirect('order_management')
    else:
        form = OrderForm()
    
    return render(request, 'core/admin/order_management.html', {
        'orders': orders,
        'form': form,
        'products': products,
        'agents': delivery_spots,  # Still called agents in template for now
    })

@login_required
@admin_required
def assign_order(request, order_id):
    """Assign order to delivery agent"""
    try:
        order = Order.objects.get(id=order_id)
        if order.status == 'pending':
            order.status = 'assigned'
            order.save()
            messages.success(request, f'Order #{order.id} has been assigned successfully!')
        else:
            messages.warning(request, f'Order #{order.id} cannot be assigned in its current status.')
    except Order.DoesNotExist:
        messages.error(request, 'Order not found!')
    
    return redirect('order_management')
@login_required
@admin_required
def delivery_spot_customers_api(request, delivery_spot_id):
    """API endpoint to get customers for a specific delivery spot"""
    try:
        delivery_spot = DeliverySpot.objects.get(id=delivery_spot_id)
        customers = Customer.objects.filter(delivery_spot=delivery_spot).select_related('user')
        
        customer_data = []
        for customer in customers:
            customer_data.append({
                'id': customer.id,
                'full_name': customer.user.get_full_name(),
                'phone': customer.user.phone,
                'address': f"{customer.sub_city}",
                'house_number': customer.house_number
            })
        
        return JsonResponse({
            'success': True,
            'customers': customer_data,
            'delivery_spot_name': delivery_spot.name,
            'customer_count': len(customer_data)
        })
    except DeliverySpot.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Delivery spot not found'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@login_required
@admin_required
def create_bulk_orders(request):
    """Create orders for all customers under a specific delivery spot"""
    if request.method == 'POST':
        try:
            print(f"=== CREATE BULK ORDERS STARTED ===")
            
            delivery_spot_id = request.POST.get('agent_id')
            deadline = request.POST.get('deadline')
            order_items_json = request.POST.get('order_items')
            total_amount = request.POST.get('total_amount')
            send_sms = True  # Always send SMS
            
            print(f"📦 Received data:")
            print(f"   - delivery_spot_id: {delivery_spot_id}")
            print(f"   - deadline: {deadline}")
            print(f"   - order_items_json: {order_items_json}")
            print(f"   - total_amount: {total_amount}")
            print(f"   - send_sms: {send_sms}")
            
            # Validate required fields
            if not all([delivery_spot_id, deadline, order_items_json]):
                error_msg = f'Missing required fields: delivery_spot_id={delivery_spot_id}, deadline={deadline}, order_items_json={bool(order_items_json)}'
                print(f"❌ {error_msg}")
                return JsonResponse({
                    'success': False,
                    'error': error_msg
                })
            
            delivery_spot = DeliverySpot.objects.get(id=delivery_spot_id)
            order_items_data = json.loads(order_items_json)
            
            print(f"🏪 Delivery Spot: {delivery_spot.name}")
            print(f"📋 Order Items: {len(order_items_data)} items")
            
            # Get customers for this delivery spot
            customers = Customer.objects.filter(delivery_spot=delivery_spot).distinct()
            print(f"👥 Customers found: {customers.count()}")
            
            if not customers.exists():
                print(f"❌ No customers found for delivery spot")
                return JsonResponse({
                    'success': False,
                    'error': 'No customers found for this delivery spot'
                })
            
            created_orders = []
            sms_results = []
            
            # Generate Amharic SMS message template
            if send_sms:
                print(f"📱 SMS is ENABLED - generating message")
                sms_message = generate_amharic_sms_message(order_items_data, total_amount, delivery_spot.name, deadline)
                print(f"📱 Generated SMS message: {sms_message[:100]}...")
            else:
                print(f"📱 SMS is DISABLED")
            
            # Create order for each customer
            for customer in customers:
                print(f"👤 Processing customer: {customer.user.get_full_name()} - {customer.user.phone}")
                
                # Create order with status 'assigned'
                order = Order.objects.create(
                    customer=customer,
                    delivery_spot=delivery_spot,
                    total_amount=total_amount,
                    deadline=deadline,
                    status='assigned'
                )
                
                print(f"✅ Created order #{order.id} for {customer.user.get_full_name()}")
                
                # Create order items
                for item_data in order_items_data:
                    try:
                        product = Product.objects.get(id=item_data['product_id'])
                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            quantity=item_data['quantity'],
                            unit_price=item_data['unit_price']
                        )
                        print(f"   📦 Added item: {product.name} x {item_data['quantity']}")
                    except Product.DoesNotExist:
                        print(f"   ❌ Product not found: {item_data['product_id']}")
                        continue
                
                created_orders.append(order)
                
                # Send SMS if enabled
                if send_sms:
                    try:
                        print(f"   📤 Sending SMS to {customer.user.phone}...")
                        sms_sent = send_geezsms(customer.user.phone, sms_message)
                        print(f"   📱 SMS result: {sms_sent}")
                        
                        sms_results.append({
                            'customer': customer.user.get_full_name(),
                            'phone': customer.user.phone,
                            'success': sms_sent
                        })
                    except Exception as e:
                        print(f"   ❌ SMS error for {customer.user.phone}: {e}")
                        sms_results.append({
                            'customer': customer.user.get_full_name(),
                            'phone': customer.user.phone,
                            'success': False,
                            'error': str(e)
                        })
                else:
                    print(f"   📱 SMS skipped (disabled)")
            
            # Prepare success message
            success_message = f'Successfully created {len(created_orders)} orders for delivery spot {delivery_spot.name}'
            
            if send_sms:
                successful_sms = sum(1 for result in sms_results if result['success'])
                success_message += f' and sent {successful_sms}/{len(sms_results)} SMS notifications'
                print(f"📊 SMS Summary: {successful_sms} successful out of {len(sms_results)}")
            
            print(f"✅ BULK ORDER CREATION COMPLETED: {success_message}")
            
            return JsonResponse({
                'success': True,
                'message': success_message,
                'order_count': len(created_orders),
                'sms_results': sms_results if send_sms else []
            })
            
        except Exception as e:
            print(f"💥 ERROR in create_bulk_orders: {e}")
            import traceback
            print(f"Traceback: {traceback.format_exc()}")
            return JsonResponse({
                'success': False,
                'error': f'Unexpected error: {str(e)}'
            })
    
    print(f"❌ Invalid request method: {request.method}")
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

def generate_amharic_sms_message(order_items, total_amount, delivery_spot, deadline):
    """Generate Amharic SMS message with order details"""
    
    # Build items list in Amharic
    items_text = ""
    for item in order_items:
        items_text += f"› {item['product_name']} - {item['quantity']} {item['unit']}\n"
    
    message = f"""ውድ ደንበኛ፣

አዲስ ትዕዛዝ ተጠናቅቋል።

የትዕዛዝ ዝርዝር፡
{items_text}
የጠቅላላ ዋጋ፡ ETB {total_amount}
የመረከብያ ቦታ፡ {delivery_spot}
የመጨረሻ ቀን፡ {deadline}

እባክዎ የእርስዎን NFC ካርድ በመያዝ ወደ መረከብያ ቦታ ይሂዱ።

ለበለጠ መረጃ በዚህ ስልክ ቁጥር ይደውሉ።
091010339
እናመሰግናለን!"""
    
    return message



@login_required
@admin_required
def customer_management(request):
    customers = Customer.objects.all().select_related('user', 'woreda', 'delivery_spot').order_by('user__first_name')
    
    # Get all woredas and delivery spots for the forms
    woredas = Woreda.objects.all()
    delivery_spots = DeliverySpot.objects.all().select_related('woreda')
    
    if request.method == 'POST':
        user_form = CustomUserCreationForm(request.POST)
        customer_form = CustomerForm(request.POST)
        
        if user_form.is_valid() and customer_form.is_valid():
            try:
                with transaction.atomic():
                    # Create user
                    user = user_form.save(commit=False)
                    user.role = 'customer'
                    user.save()
                    
                    # Create customer profile
                    customer = customer_form.save(commit=False)
                    customer.user = user
                    
                    # Set sub_city from selected woreda
                    if customer.woreda:
                        customer.sub_city = customer.woreda.sub_city
                    
                    customer.save()
                    
                    messages.success(request, f'Customer {user.get_full_name()} registered successfully!')
                    return redirect('customer_management')
                    
            except Exception as e:
                messages.error(request, f'Error creating customer: {str(e)}')
        else:
            # Collect form errors
            errors = []
            if user_form.errors:
                errors.extend([f"User: {error}" for error in user_form.errors.values()])
            if customer_form.errors:
                errors.extend([f"Customer: {error}" for error in customer_form.errors.values()])
            messages.error(request, ' '.join(errors))
    else:
        user_form = CustomUserCreationForm()
        customer_form = CustomerForm()
    
    return render(request, 'core/admin/customer_management.html', {
        'customers': customers,
        'user_form': user_form,
        'customer_form': customer_form,
        'woredas': woredas,  # Add this
        'delivery_spots': delivery_spots,  # Add this
    })

@require_GET
@login_required
@admin_required
def view_customer(request, customer_id):
    try:
        customer = get_object_or_404(Customer.objects.select_related('user', 'woreda', 'delivery_spot'), id=customer_id)
        
        # Get photo URL or default
        photo_html = ""
        if customer.user.photo:
            photo_html = f'<img src="{customer.user.photo.url}" alt="Profile Photo" class="rounded-circle" style="width: 120px; height: 120px; object-fit: cover;">'
        else:
            photo_html = '''
            <div class="bg-secondary rounded-circle d-flex align-items-center justify-content-center" 
                 style="width: 120px; height: 120px;">
                <i class="fas fa-user fa-3x text-white"></i>
            </div>
            '''
        
        # Generate HTML for customer details with FIXED dimensions
        html = f"""
        <div class="customer-details-container">
            <div class="row">
                <div class="col-md-3 text-center">
                    <div class="mb-3">
                        {photo_html}
                    </div>
                    <h5 class="mt-2">{customer.user.get_full_name()}</h5>
                    <p class="text-muted mb-0">{customer.user.username}</p>
                    <span class="badge bg-{'info' if customer.customer_type == 'household' else 'warning'} mt-1">
                        {customer.get_customer_type_display()}
                    </span>
                </div>
                <div class="col-md-9">
                    <div class="row">
                        <div class="col-md-6">
                            <h6>Personal Information</h6>
                            <table class="table table-bordered">
                                <tr>
                                    <th>Email:</th>
                                    <td>{customer.user.email or 'N/A'}</td>
                                </tr>
                                <tr>
                                    <th>Phone:</th>
                                    <td>{customer.user.phone}</td>
                                </tr>
                                <tr>
                                    <th>NFC ID:</th>
                                    <td><code>{customer.nfc_id}</code></td>
                                </tr>
                            </table>
                        </div>
                        <div class="col-md-6">
                            <h6>Location Information</h6>
                            <table class="table table-bordered">
                                <tr>
                                    <th>Sub City:</th>
                                    <td>{customer.sub_city}</td>
                                </tr>
                                <tr>
                                    <th>Woreda:</th>
                                    <td>{customer.woreda.name}</td>
                                </tr>
                                <tr>
                                    <th>House Number:</th>
                                    <td>{customer.house_number}</td>
                                </tr>
                                <tr>
                                    <th>Delivery Spot:</th>
                                    <td>{customer.delivery_spot.name}</td>
                                </tr>
                                <tr>
                                    <th>Family Size:</th>
                                    <td>{customer.family_size or 'N/A'}</td>
                                </tr>
                            </table>
                        </div>
                    </div>
        """
        
        # Add service provider fields if applicable
        if customer.customer_type == 'service_provider':
            html += f"""
            <div class="row mt-3">
                <div class="col-12">
                    <h6>Business Information</h6>
                    <table class="table table-bordered">
                        <tr>
                            <th>TIN Number:</th>
                            <td>{customer.tin or 'N/A'}</td>
                        </tr>
                        <tr>
                            <th>License Number:</th>
                            <td>{customer.license_number or 'N/A'}</td>
                        </tr>
                        <tr>
                            <th>Field of Work:</th>
                            <td>{customer.field_of_work or 'N/A'}</td>
                        </tr>
                    </table>
                </div>
            </div>
            """
        
        # Add map section with FIXED dimensions
        if customer.latitude and customer.longitude:
            lat = float(customer.latitude)
            lng = float(customer.longitude)
            
            # Static map URL
            static_map_url = f"https://static-maps.yandex.ru/1.x/?lang=en_US&ll={lng},{lat}&z=15&l=map&pt={lng},{lat},pm2rdm"
            google_maps_url = f"https://www.google.com/maps?q={lat},{lng}&z=15"
            openstreetmap_url = f"https://www.openstreetmap.org/?mlat={lat}&mlon={lng}#map=15/{lat}/{lng}"
            
            html += f"""
            <div class="row mt-3">
                <div class="col-12">
                    <h6>Location Map</h6>
                    <div class="card">
                        <div class="card-body">
                            <div class="static-map-container">
                                <img src="{static_map_url}" 
                                     alt="Customer Location Map" 
                                     class="static-map-img"
                                     onerror="this.style.display='none'; document.getElementById('map-fallback-{customer.id}').style.display='block';">
                                <div id="map-fallback-{customer.id}" class="text-center py-4" style="display: none; background: #f8f9fa; border-radius: 8px;">
                                    <i class="fas fa-map-marked-alt fa-2x text-muted mb-2"></i>
                                    <p class="text-muted mb-0">Map preview unavailable</p>
                                </div>
                            </div>
                            <div class="mt-3">
                                <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">
                                    <small class="text-muted">
                                        <i class="fas fa-map-marker-alt me-1"></i>
                                        Coordinates: {lat:.6f}, {lng:.6f}
                                    </small>
                                    <div class="d-flex gap-2">
                                        <a href="{google_maps_url}" target="_blank" class="btn btn-sm btn-outline-primary">
                                            <i class="fas fa-external-link-alt me-1"></i>Google Maps
                                        </a>
                                        <a href="{openstreetmap_url}" target="_blank" class="btn btn-sm btn-outline-success">
                                            <i class="fas fa-external-link-alt me-1"></i>OpenStreetMap
                                        </a>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            """
        else:
            html += """
            <div class="row mt-3">
                <div class="col-12">
                    <div class="alert alert-info">
                        <i class="fas fa-info-circle me-2"></i>
                        No location coordinates available for this customer.
                    </div>
                </div>
            </div>
            """
        
        html += "</div></div></div>"  # Close all divs
        
        return JsonResponse({
            'html': html,
            'customer': {
                'latitude': float(customer.latitude) if customer.latitude else None,
                'longitude': float(customer.longitude) if customer.longitude else None,
            }
        })
        
    except Exception as e:
        return JsonResponse({
            'error': f'Error loading customer: {str(e)}'
        }, status=400)

@require_GET
@login_required
@admin_required
def edit_customer(request, customer_id):
    try:
        customer = get_object_or_404(Customer.objects.select_related('user', 'woreda', 'delivery_spot'), id=customer_id)
        customer_form = CustomerForm(instance=customer)
        
        # Generate the edit form HTML
        html = f"""
        <div class="row">
            <div class="col-md-6">
                <div class="mb-3">
                    <label class="form-label">Customer Type *</label>
                    {customer_form['customer_type']}
                </div>
            </div>
            <div class="col-md-6">
                <div class="mb-3">
                    <label class="form-label">NFC ID *</label>
                    <div class="input-group">
                        {customer_form['nfc_id']}
                        <button type="button" class="btn btn-outline-secondary" id="editGenerateNfcBtn">
                            <i class="fas fa-sync"></i>
                        </button>
                    </div>
                </div>
            </div>
        </div>

        <div class="row">
            <div class="col-md-4">
                <div class="mb-3">
                    <label class="form-label">Sub City *</label>
                    <input type="text" name="sub_city" class="form-control" required 
                           value="{customer.sub_city}" id="edit_id_sub_city">
                </div>
            </div>
            <div class="col-md-4">
                <div class="mb-3">
                    <label class="form-label">Woreda *</label>
                    <select name="woreda" class="form-control" required id="edit_id_woreda">
                        <option value="">Select Woreda</option>
        """
        
        # Add woreda options
        for woreda in Woreda.objects.all():
            selected = 'selected' if customer.woreda_id == woreda.id else ''
            html += f'<option value="{woreda.id}" data-subcity="{woreda.sub_city}" {selected}>{woreda.name}</option>'
        
        html += f"""
                    </select>
                </div>
            </div>
            <div class="col-md-4">
                <div class="mb-3">
                    <label class="form-label">House Number *</label>
                    {customer_form['house_number']}
                </div>
            </div>
        </div>

        <div class="row">
            <div class="col-md-6">
                <div class="mb-3">
                    <label class="form-label">Delivery Spot *</label>
                    <select name="delivery_spot" class="form-control" required id="edit_id_delivery_spot">
                        <option value="">Select Delivery Spot</option>
        """
        
        # Add delivery spot options
        for spot in DeliverySpot.objects.all().select_related('woreda'):
            selected = 'selected' if customer.delivery_spot_id == spot.id else ''
            html += f'<option value="{spot.id}" data-woreda="{spot.woreda.id}" {selected}>{spot.name} - {spot.woreda.name}</option>'
        
        html += f"""
                    </select>
                </div>
            </div>
            <div class="col-md-6" id="editFamilySizeField">
                <div class="mb-3">
                    <label class="form-label">Family Size</label>
                    {customer_form['family_size']}
                </div>
            </div>
        </div>

        <div id="editServiceProviderFields" style="display: {'block' if customer.customer_type == 'service_provider' else 'none'};">
            <div class="row">
                <div class="col-md-4">
                    <div class="mb-3">
                        <label class="form-label">TIN Number</label>
                        {customer_form['tin']}
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="mb-3">
                        <label class="form-label">License Number</label>
                        {customer_form['license_number']}
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="mb-3">
                        <label class="form-label">Field of Work</label>
                        {customer_form['field_of_work']}
                    </div>
                </div>
            </div>
        </div>

        <div class="row">
            <div class="col-md-6">
                <div class="mb-3">
                    <label class="form-label">Latitude</label>
                    {customer_form['latitude']}
                </div>
            </div>
            <div class="col-md-6">
                <div class="mb-3">
                    <label class="form-label">Longitude</label>
                    {customer_form['longitude']}
                </div>
            </div>
        </div>

        <div class="mb-3">
            <label class="form-label">Location Map</label>
            <div id="editCustomerMap" style="height: 300px; border-radius: 8px; border: 1px solid #ddd;"></div>
            <small class="form-text text-muted">Click on the map to update customer location coordinates</small>
        </div>
        """
        
        return JsonResponse({
            'html': html,
            'customer': {
                'latitude': float(customer.latitude) if customer.latitude else 9.0054,
                'longitude': float(customer.longitude) if customer.longitude else 38.7636,
                'customer_type': customer.customer_type
            }
        })
        
    except Exception as e:
        return JsonResponse({
            'error': f'Error loading customer form: {str(e)}'
        }, status=400)

@require_POST
@login_required
@admin_required
def update_customer(request, customer_id):
    try:
        customer = get_object_or_404(Customer.objects.select_related('user'), id=customer_id)
        customer_form = CustomerForm(request.POST, instance=customer)
        
        if customer_form.is_valid():
            with transaction.atomic():
                customer = customer_form.save(commit=False)
                
                # Update sub_city from selected woreda
                if customer.woreda:
                    customer.sub_city = customer.woreda.sub_city
                
                customer.save()
                
                return JsonResponse({
                    'success': True,
                    'message': 'Customer updated successfully!',
                    'customer': {
                        'id': customer.id,
                        'full_name': customer.user.get_full_name(),
                        'email': customer.user.email,
                        'phone': customer.user.phone,
                        'customer_type': customer.customer_type,
                        'customer_type_display': customer.get_customer_type_display(),
                        'woreda_name': customer.woreda.name,
                        'delivery_spot_name': customer.delivery_spot.name,
                        'nfc_id': customer.nfc_id,
                    }
                })
        else:
            return JsonResponse({
                'success': False,
                'message': 'Form errors: ' + str(customer_form.errors)
            })
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Error updating customer: {str(e)}'
        })

@require_POST
@login_required
@admin_required
def delete_customer(request, customer_id):
    try:
        customer = get_object_or_404(Customer.objects.select_related('user'), id=customer_id)
        user = customer.user
        customer_name = user.get_full_name()
        
        with transaction.atomic():
            # Delete customer and user
            customer.delete()
            user.delete()
        
        return JsonResponse({
            'success': True,
            'message': f'Customer "{customer_name}" deleted successfully!'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Error deleting customer: {str(e)}'
        })


@login_required
@admin_required
def add_customer_ajax(request):
    """AJAX endpoint for adding customers"""
    try:
        print("=== ADD CUSTOMER AJAX STARTED ===")
        print("POST data:", dict(request.POST))
        print("FILES data:", dict(request.FILES))

        with transaction.atomic():
            # Create copies of POST data to modify
            user_post_data = request.POST.copy()
            
            # Use request.FILES for file uploads
            user_form = CustomUserCreationForm(user_post_data, request.FILES)
            customer_form = CustomerForm(request.POST)
            
            print("User form valid:", user_form.is_valid())
            print("Customer form valid:", customer_form.is_valid())
            
            if not user_form.is_valid():
                print("USER FORM ERRORS:", user_form.errors.as_json())
            
            if not customer_form.is_valid():
                print("CUSTOMER FORM ERRORS:", customer_form.errors.as_json())
            
            if user_form.is_valid() and customer_form.is_valid():
                # Create user
                user = user_form.save(commit=False)
                user.role = 'customer'
                user.save()
                print(f"User created: {user.username}")
                
                # Create customer profile
                customer = customer_form.save(commit=False)
                customer.user = user
                
                # Set sub_city from selected woreda
                if customer.woreda:
                    customer.sub_city = customer.woreda.sub_city
                    print(f"Set sub_city to: {customer.sub_city}")
                
                customer.save()
                print(f"Customer profile created for: {user.get_full_name()}")
                
                return JsonResponse({
                    'success': True,
                    'message': 'Customer added successfully!',
                    'customer': {
                        'id': customer.id,
                        'full_name': user.get_full_name(),
                        'email': user.email,
                        'phone': user.phone,
                        'customer_type': customer.customer_type,
                        'customer_type_display': customer.get_customer_type_display(),
                        'woreda_name': customer.woreda.name,
                        'delivery_spot_name': customer.delivery_spot.name,
                        'nfc_id': customer.nfc_id,
                        'photo_url': user.photo.url if user.photo else None,
                    }
                })
            else:
                # Collect form errors
                errors = {}
                if user_form.errors:
                    errors['user'] = dict(user_form.errors)
                if customer_form.errors:
                    errors['customer'] = dict(customer_form.errors)
                
                print("FORM VALIDATION FAILED WITH ERRORS:", errors)
                
                return JsonResponse({
                    'success': False,
                    'message': 'Form validation failed. Please check the form data.',
                    'errors': errors
                }, status=400)
                
    except Exception as e:
        import traceback
        print("EXCEPTION OCCURRED:", str(e))
        print("TRACEBACK:", traceback.format_exc())
        
        return JsonResponse({
            'success': False,
            'message': f'Error adding customer: {str(e)}'
        }, status=500)
@login_required
@admin_required
def agent_management(request):
    agents = DeliverySpot.objects.all().select_related('user', 'woreda').order_by('name')
    
    if request.method == 'POST':
        # Use regular forms instead of ModelForm to handle user creation
        username = request.POST.get('username')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        
        # Agent details
        name = request.POST.get('name')
        woreda_id = request.POST.get('woreda')
        sub_city = request.POST.get('sub_city')
        latitude = request.POST.get('latitude')
        longitude = request.POST.get('longitude')
        
        # Basic validation
        if not all([username, password, phone, name, woreda_id, sub_city]):
            messages.error(request, 'Please fill all required fields.')
        else:
            try:
                # Check if username already exists
                if CustomUser.objects.filter(username=username).exists():
                    messages.error(request, 'Username already exists. Please choose a different one.')
                else:
                    # Create user
                    user = CustomUser.objects.create_user(
                        username=username,
                        password=password,
                        first_name=first_name,
                        last_name=last_name,
                        email=email,
                        phone=phone,
                        role='agent'
                    )
                    
                    # Create agent profile
                    woreda = Woreda.objects.get(id=woreda_id)
                    agent = DeliverySpot.objects.create(
                        name=name,
                        phone=phone,
                        sub_city=sub_city,
                        woreda=woreda,
                        latitude=latitude or 0,
                        longitude=longitude or 0,
                        user=user
                    )
                    
                    messages.success(request, f'Delivery agent {agent.name} created successfully!')
                    return redirect('agent_management')
                    
            except Exception as e:
                messages.error(request, f'Error creating agent: {str(e)}')
    
    woredas = Woreda.objects.all()
    return render(request, 'core/admin/agent_management.html', {
        'agents': agents,
        'woredas': woredas
    })
@login_required
@admin_required
def purchase_management(request):
    purchases = Purchase.objects.all().select_related('supplier', 'product', 'delivery_spot').order_by('-purchase_date')
    
    if request.method == 'POST':
        # ... existing purchase creation code ...
        pass
    
    # Get data for the form
    suppliers = Supplier.objects.all()
    products = Product.objects.filter(is_active=True)
    delivery_spots = DeliverySpot.objects.all()
    
    return render(request, 'core/admin/purchase_management.html', {
        'purchases': purchases,
        'suppliers': suppliers,
        'products': products,
        'delivery_spots': delivery_spots
    })

# views.py
from decimal import Decimal
import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt

@require_POST
def add_purchase(request):
    try:
        supplier_id = request.POST.get('supplier')
        product_id = request.POST.get('product')
        quantity = Decimal(request.POST.get('quantity'))
        unit_price = Decimal(request.POST.get('unit_price'))
        delivery_spot_id = request.POST.get('delivery_spot')
        
        # Calculate total amount using Decimal
        total_amount = quantity * unit_price
        
        # Create purchase
        purchase = Purchase.objects.create(
            supplier_id=supplier_id,
            product_id=product_id,
            quantity=quantity,
            unit_price=unit_price,
            total_amount=total_amount,
            delivery_spot_id=delivery_spot_id
        )
        
        # Update stock - ensure all values are Decimal
        stock, created = Stock.objects.get_or_create(
            product_id=product_id,
            delivery_spot_id=delivery_spot_id,
            defaults={'quantity': Decimal('0.00')}
        )
        
        # Use Decimal for arithmetic
        stock.quantity += Decimal(str(quantity))
        stock.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Purchase added successfully!',
            'purchase': {
                'id': purchase.id,
                'supplier_name': purchase.supplier.name,
                'supplier_contact': purchase.supplier.contact_person,
                'product_name': purchase.product.name,
                'product_unit': purchase.product.unit,
                'quantity': float(purchase.quantity),  # Convert to float for JSON
                'unit_price': float(purchase.unit_price),
                'total_amount': float(purchase.total_amount),
                'delivery_spot_name': purchase.delivery_spot.name,
                'purchase_date': purchase.purchase_date.strftime("%b %d, %Y")
            }
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Error adding purchase: {str(e)}'
        })

@require_POST
def edit_purchase(request, purchase_id):
    try:
        purchase = Purchase.objects.get(id=purchase_id)
        
        # Store old values for stock adjustment
        old_quantity = purchase.quantity
        old_product_id = purchase.product_id
        old_delivery_spot_id = purchase.delivery_spot_id
        
        # Get new values
        supplier_id = request.POST.get('supplier')
        product_id = request.POST.get('product')
        quantity = Decimal(request.POST.get('quantity'))
        unit_price = Decimal(request.POST.get('unit_price'))
        delivery_spot_id = request.POST.get('delivery_spot')
        
        # Calculate total amount
        total_amount = quantity * unit_price
        
        # Reverse old stock
        if old_product_id and old_delivery_spot_id:
            try:
                old_stock = Stock.objects.get(
                    product_id=old_product_id,
                    delivery_spot_id=old_delivery_spot_id
                )
                old_stock.quantity -= old_quantity
                old_stock.save()
            except Stock.DoesNotExist:
                pass
        
        # Update purchase
        purchase.supplier_id = supplier_id
        purchase.product_id = product_id
        purchase.quantity = quantity
        purchase.unit_price = unit_price
        purchase.total_amount = total_amount
        purchase.delivery_spot_id = delivery_spot_id
        purchase.save()
        
        # Update new stock
        stock, created = Stock.objects.get_or_create(
            product_id=product_id,
            delivery_spot_id=delivery_spot_id,
            defaults={'quantity': Decimal('0.00')}
        )
        stock.quantity += quantity
        stock.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Purchase updated successfully!',
            'purchase': {
                'id': purchase.id,
                'supplier_name': purchase.supplier.name,
                'supplier_contact': purchase.supplier.contact_person,
                'product_name': purchase.product.name,
                'product_unit': purchase.product.unit,
                'quantity': float(purchase.quantity),
                'unit_price': float(purchase.unit_price),
                'total_amount': float(purchase.total_amount),
                'delivery_spot_name': purchase.delivery_spot.name,
                'purchase_date': purchase.purchase_date.strftime("%b %d, %Y")
            }
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Error updating purchase: {str(e)}'
        })
@login_required
@admin_required
def delete_purchase(request, purchase_id):
    purchase = get_object_or_404(Purchase, id=purchase_id)
    
    if request.method == 'POST':
        try:
            # Reverse stock update before deleting
            try:
                stock = Stock.objects.get(
                    product=purchase.product,
                    delivery_spot=purchase.delivery_spot
                )
                stock.quantity -= purchase.quantity
                if stock.quantity < 0:
                    stock.quantity = 0
                stock.save()
            except Stock.DoesNotExist:
                pass
            
            # Delete associated transaction
            try:
                transaction = Transaction.objects.get(purchase=purchase)
                transaction.delete()
            except Transaction.DoesNotExist:
                pass
            
            # Delete purchase
            purchase_id = purchase.id
            purchase.delete()
            
            return JsonResponse({
                'success': True,
                'message': f'Purchase #{purchase_id} deleted successfully! Stock levels adjusted.'
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Error deleting purchase: {str(e)}'
            })
    
    # If not POST, return error
    return JsonResponse({
        'success': False,
        'message': 'Invalid request method'
    })
@login_required
@admin_required
def stock_report(request):
    # Get all delivery spots for the filter
    delivery_spots = DeliverySpot.objects.all().select_related('woreda', 'user')
    
    # Get selected delivery spot from filter
    selected_spot_id = request.GET.get('delivery_spot')
    
    if selected_spot_id:
        stocks = Stock.objects.filter(
            delivery_spot_id=selected_spot_id
        ).select_related('product', 'delivery_spot').order_by('product__name')
    else:
        stocks = Stock.objects.select_related('product', 'delivery_spot').all().order_by('delivery_spot__name', 'product__name')
    
    # Calculate summary statistics
    total_products = Product.objects.filter(is_active=True).count()
    total_delivery_spots = DeliverySpot.objects.count()
    low_stock_items = stocks.filter(quantity__lte=10, quantity__gt=0).count()
    out_of_stock_items = stocks.filter(quantity=0).count()
    
    context = {
        'stocks': stocks,
        'delivery_spots': delivery_spots,
        'selected_spot_id': selected_spot_id,
        'total_products': total_products,
        'total_delivery_spots': total_delivery_spots,
        'low_stock_items': low_stock_items,
        'out_of_stock_items': out_of_stock_items,
    }
    
    return render(request, 'core/admin/stock_report.html', context)


@login_required
@admin_required
def view_transactions_api(request):
    """API endpoint to get transactions for a specific product and delivery spot"""
    try:
        product_id = request.GET.get('product_id')
        delivery_spot_id = request.GET.get('delivery_spot_id')
        
        if not product_id or not delivery_spot_id:
            return JsonResponse({
                'success': False,
                'error': 'Product ID and Delivery Spot ID are required'
            }, status=400)
        
        # Get order transactions (sales)
        order_transactions = Transaction.objects.filter(
            transaction_type='order',
            order__orderitem__product_id=product_id,
            delivery_spot_id=delivery_spot_id
        ).select_related('order', 'order__customer__user').prefetch_related('order__orderitem_set')
        
        # Get purchase transactions
        purchase_transactions = Transaction.objects.filter(
            transaction_type='purchase',
            purchase__product_id=product_id,
            delivery_spot_id=delivery_spot_id
        ).select_related('purchase', 'purchase__supplier')
        
        transactions_data = []
        
        # Process order transactions (sales)
        for transaction in order_transactions:
            # Find the specific order item for this product
            order_item = None
            for item in transaction.order.orderitem_set.all():
                if item.product_id == int(product_id):
                    order_item = item
                    break
            
            if order_item:
                transactions_data.append({
                    'transaction_type': 'order',
                    'amount': float(transaction.amount),
                    'timestamp': transaction.timestamp.strftime("%b %d, %Y %H:%M"),
                    'order_id': transaction.order.id,
                    'customer_name': transaction.order.customer.user.get_full_name(),
                    'quantity': float(order_item.quantity),
                    'unit': order_item.product.unit,
                    'unit_price': float(order_item.unit_price)
                })
        
        # Process purchase transactions
        for transaction in purchase_transactions:
            transactions_data.append({
                'transaction_type': 'purchase',
                'amount': float(transaction.amount),
                'timestamp': transaction.timestamp.strftime("%b %d, %Y %H:%M"),
                'purchase_id': transaction.purchase.id,
                'supplier_name': transaction.purchase.supplier.name,
                'quantity': float(transaction.purchase.quantity),
                'unit': transaction.purchase.product.unit,
                'unit_price': float(transaction.purchase.unit_price)
            })
        
        # Sort transactions by timestamp (newest first)
        transactions_data.sort(key=lambda x: x['timestamp'], reverse=True)
        
        # Calculate summary
        total_sales = sum(t['amount'] for t in transactions_data if t['transaction_type'] == 'order')
        total_purchases = sum(t['amount'] for t in transactions_data if t['transaction_type'] == 'purchase')
        net_revenue = total_sales - total_purchases
        
        return JsonResponse({
            'success': True,
            'transactions': transactions_data,
            'summary': {
                'total_sales': f"{total_sales:.2f}",
                'total_purchases': f"{total_purchases:.2f}",
                'net_revenue': f"{net_revenue:.2f}",
                'transaction_count': len(transactions_data)
            }
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Error loading transactions: {str(e)}'
        }, status=500)
@login_required
@admin_required
def order_report(request):
    orders = Order.objects.select_related('customer__user', 'delivery_spot').all().order_by('-created_at')
    
    # Filtering
    status_filter = request.GET.get('status')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    delivery_spot_filter = request.GET.get('delivery_spot')
    
    if status_filter:
        orders = orders.filter(status=status_filter)
    if date_from:
        orders = orders.filter(created_at__date__gte=date_from)
    if date_to:
        orders = orders.filter(created_at__date__lte=date_to)
    if delivery_spot_filter:
        orders = orders.filter(delivery_spot_id=delivery_spot_filter)
    
    # Summary statistics
    total_orders = orders.count()
    total_revenue = orders.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    delivered_orders = orders.filter(status='delivered').count()
    assigned_orders = orders.filter(status='assigned').count()
    pending_orders = orders.filter(status='pending').count()
    cancelled_orders = orders.filter(status='cancelled').count()
    
    context = {
        'orders': orders,  # Filtered orders queryset
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'delivered_orders': delivered_orders,
        'assigned_orders': assigned_orders,
        'pending_orders': pending_orders,
        'cancelled_orders': cancelled_orders,
        'delivery_spots': DeliverySpot.objects.all(),
        'now': timezone.now(),
    }
    
    return render(request, 'core/admin/order_report.html', context)

# Agent Views
@login_required
@agent_required
def agent_orders(request):
    try:
        agent = DeliverySpot.objects.get(user=request.user)
        orders = Order.objects.filter(
            delivery_spot=agent, 
            status='assigned'
        ).select_related('customer__user').order_by('deadline')
        
        context = {
            'agent': agent,
            'orders': orders,
            'now': timezone.now(),
        }
        return render(request, 'core/agent/orders.html', context)
    except DeliverySpot.DoesNotExist:
        messages.error(request, "Delivery spot profile not found.")
        return redirect('dashboard')

@login_required
@agent_required
def nfc_verification(request):
    agent = get_object_or_404(DeliverySpot, user=request.user)
    
    if request.method == 'POST':
        nfc_id = request.POST.get('nfc_id')
        try:
            customer = Customer.objects.get(nfc_id=nfc_id)
            active_orders = Order.objects.filter(
                customer=customer, 
                status='assigned'
            ).select_related('delivery_spot').prefetch_related('orderitem_set__product')
            
            context = {
                'customer': customer,
                'orders': active_orders,
                'agent': agent,
                'now': timezone.now(),  # Add this for deadline comparison
            }
            return render(request, 'core/agent/nfc_verification.html', context)
            
        except Customer.DoesNotExist:
            messages.error(request, 'Customer not found with this NFC ID. Please check the card and try again.')
    
    return render(request, 'core/agent/nfc_verification.html', {'agent': agent})

# Add this debug view
@login_required
@agent_required
def debug_url_test(request, order_id):
    """Debug view to test if URL is working"""
    print(f"=== DEBUG URL TEST ===")
    print(f"Order ID: {order_id}")
    print(f"User: {request.user}")
    print(f"Method: {request.method}")
    
    return JsonResponse({
        'debug': True,
        'order_id': order_id,
        'user': request.user.username,
        'method': request.method,
        'message': 'URL is working correctly!'
    })
@login_required
@agent_required
def complete_order(request, order_id):
    print(f"=== COMPLETE ORDER VIEW CALLED ===")
    print(f"Order ID: {order_id}")
    print(f"User: {request.user.username}")
    print(f"User Role: {request.user.role}")
    print(f"Request Method: {request.method}")
    print(f"Headers: {dict(request.headers)}")
    
    try:
        # Get the agent
        agent = DeliverySpot.objects.get(user=request.user)
        print(f"Agent: {agent.name}")
        print(f"Agent ID: {agent.id}")
        
        # Try to get the order
        try:
            order = Order.objects.get(id=order_id, delivery_spot=agent, status='assigned')
            print(f"Order found: #{order.id}")
            print(f"Order Customer: {order.customer.user.get_full_name()}")
            print(f"Order Status: {order.status}")
            print(f"Order Delivery Spot: {order.delivery_spot.name}")
            
        except Order.DoesNotExist:
            print(f"❌ ORDER NOT FOUND OR NOT ACCESSIBLE")
            print(f"Looking for order_id={order_id}, delivery_spot={agent.id}, status=assigned")
            
            # Check what orders actually exist for this agent
            agent_orders = Order.objects.filter(delivery_spot=agent)
            print(f"Agent's orders: {list(agent_orders.values_list('id', 'status'))}")
            
            # Check if order exists at all
            try:
                order_exists = Order.objects.get(id=order_id)
                print(f"Order exists but: delivery_spot={order_exists.delivery_spot.id}, status={order_exists.status}")
            except Order.DoesNotExist:
                print(f"Order {order_id} does not exist in database")
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': f'Order #{order_id} not found or not accessible to your delivery spot.'
                }, status=404)
            else:
                messages.error(request, f'Order #{order_id} not found or not accessible.')
                return redirect('nfc_verification')
        
        if request.method == 'POST':
            print(f"✅ Processing POST request for order completion")
            try:
                with transaction.atomic():
                    # Update order status
                    order.status = 'delivered'
                    order.delivered_at = timezone.now()
                    order.save()
                    print(f"✅ Order #{order.id} marked as delivered")
                    
                    # Update stock (deduct items)
                    for order_item in order.orderitem_set.all():
                        try:
                            stock = Stock.objects.get(
                                product=order_item.product,
                                delivery_spot=agent
                            )
                            stock.quantity -= order_item.quantity
                            if stock.quantity < 0:
                                stock.quantity = 0
                            stock.save()
                            print(f"✅ Updated stock for {order_item.product.name}: -{order_item.quantity}")
                        except Stock.DoesNotExist:
                            # Create stock record if it doesn't exist (with zero quantity)
                            Stock.objects.create(
                                product=order_item.product,
                                delivery_spot=agent,
                                quantity=0
                            )
                            print(f"✅ Created stock record for {order_item.product.name}")
                    
                    # Create transaction record
                    Transaction.objects.create(
                        transaction_type='order',
                        order=order,
                        amount=order.total_amount,
                        delivery_spot=agent,
                        timestamp=timezone.now()
                    )
                    print(f"✅ Created transaction record")
                    
                    # Send SMS confirmation to customer in Amharic
                    customer_phone = order.customer.user.phone
                    sms_message = generate_delivery_confirmation_sms(order)
                    
                    print(f"📱 Attempting to send SMS to {customer_phone}")
                    sms_sent = send_geezsms(customer_phone, sms_message)
                    print(f"📱 SMS sent: {sms_sent}")
                    
                    # Return JSON response
                    response_data = {
                        'success': True,
                        'message': f'Order #{order.id} marked as delivered successfully! SMS {"sent" if sms_sent else "failed to send"}.',
                        'sms_sent': sms_sent,
                        'order_id': order.id
                    }
                    print(f"✅ Returning success response: {response_data}")
                    
                    return JsonResponse(response_data)
                    
            except Exception as e:
                error_msg = f'Error completing order: {str(e)}'
                print(f"❌ ERROR in order completion: {error_msg}")
                import traceback
                print(f"Traceback: {traceback.format_exc()}")
                
                return JsonResponse({
                    'success': False,
                    'error': error_msg
                }, status=500)
        
        else:
            # GET request
            print(f"⚠️ GET request received, returning 405")
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': 'Invalid request method. Use POST.'
                }, status=405)
            
            # For non-AJAX GET requests, show the confirmation page
            order_items = order.orderitem_set.select_related('product').all()
            
            context = {
                'order': order,
                'order_items': order_items,
                'agent': agent,
            }
            return render(request, 'core/agent/complete_order.html', context)
            
    except DeliverySpot.DoesNotExist:
        print(f"❌ AGENT PROFILE NOT FOUND for user {request.user}")
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'error': 'Delivery spot profile not found.'
            }, status=404)
        else:
            messages.error(request, "Delivery spot profile not found.")
            return redirect('dashboard')
    
    except Exception as e:
        print(f"❌ UNEXPECTED ERROR: {str(e)}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'error': f'Unexpected error: {str(e)}'
            }, status=500)
        else:
            messages.error(request, f'Unexpected error: {str(e)}')
            return redirect('nfc_verification')
def generate_delivery_confirmation_sms(order):
    """Generate Amharic SMS message for delivery confirmation"""
    
    # Build items list in Amharic
    items_text = ""
    for item in order.orderitem_set.all():
        items_text += f"› {item.product.name} - {item.quantity} {item.product.get_unit_display()}\n"
    
    message = f"""ውድ ደንበኛ ሆይ,

የእርስዎ ትዕዛዝ በተሳካ ሁኔታ ተጠናቅቋል!

የትዕዛዝ ዝርዝር፡
{items_text}
ጠቅላላ ዋጋ፡ ETB {order.total_amount}
የተረከቡበት ቀን፡ {timezone.now().strftime("%b %d, %Y %H:%M")}

እናመሰግናለን ለእርስዎ ታማኝነት!
ለበለጠ መረጃ በዚህ ስልክ ቁጥር ይደውሉ።
091010339

እንደገና እንገናኝ!"""
    
    return message
@login_required
@agent_required
def order_history(request):
    agent = get_object_or_404(DeliverySpot, user=request.user)
    orders = Order.objects.filter(
        delivery_spot=agent
    ).select_related('customer__user').order_by('-created_at')
    
    context = {
        'agent': agent,
        'orders': orders,
    }
    return render(request, 'core/agent/order_history.html', context)


@login_required
@agent_required
def agent_transaction_report(request):
    agent = get_object_or_404(DeliverySpot, user=request.user)
    transactions = Transaction.objects.filter(
        delivery_spot=agent
    ).select_related('order', 'purchase').order_by('-timestamp')
    
    context = {
        'agent': agent,
        'transactions': transactions,
    }
    return render(request, 'core/agent/transaction_report.html', context)

# Woreda Views
@login_required
@woreda_required
def woreda_dashboard(request):
    woreda = get_object_or_404(Woreda, user=request.user)
    delivery_spots = DeliverySpot.objects.filter(woreda=woreda).select_related('user')
    
    total_orders = Order.objects.filter(
        delivery_spot__in=delivery_spots
    ).count()
    
    total_customers = Customer.objects.filter(
        woreda=woreda
    ).count()
    
    active_orders = Order.objects.filter(
        delivery_spot__in=delivery_spots,
        status='assigned'
    ).count()
    
    context = {
        'woreda': woreda,
        'delivery_spots': delivery_spots,
        'total_orders': total_orders,
        'total_customers': total_customers,
        'active_orders': active_orders,
    }
    return render(request, 'core/woreda/dashboard.html', context)

@login_required
@woreda_required
def woreda_stock_report(request):
    woreda = get_object_or_404(Woreda, user=request.user)
    stocks = Stock.objects.filter(
        delivery_spot__woreda=woreda
    ).select_related('product', 'delivery_spot').order_by('delivery_spot__name', 'product__name')
    
    context = {
        'woreda': woreda,
        'stocks': stocks,
    }
    return render(request, 'core/woreda/stock_report.html', context)

@login_required
@woreda_required
def woreda_transaction_report(request):
    woreda = get_object_or_404(Woreda, user=request.user)
    transactions = Transaction.objects.filter(
        delivery_spot__woreda=woreda
    ).select_related('delivery_spot', 'order', 'purchase').order_by('-timestamp')
    
    context = {
        'woreda': woreda,
        'transactions': transactions,
    }
    return render(request, 'core/woreda/transaction_report.html', context)
@login_required
@agent_required
def agent_stock_report(request):
    agent = get_object_or_404(DeliverySpot, user=request.user)
    stocks = Stock.objects.filter(delivery_spot=agent).select_related('product').order_by('product__name')
    
    # Calculate counts
    in_stock_count = stocks.filter(quantity__gt=10).count()
    low_stock_count = stocks.filter(quantity__gt=0, quantity__lte=10).count()
    out_of_stock_count = stocks.filter(quantity=0).count()
    
    context = {
        'agent': agent,
        'stocks': stocks,
        'in_stock_count': in_stock_count,
        'low_stock_count': low_stock_count,
        'out_of_stock_count': out_of_stock_count,
        'now': timezone.now(),
    }
    return render(request, 'core/agent/stock_report.html', context)
@login_required
@woreda_required
def woreda_order_report(request):
    woreda = get_object_or_404(Woreda, user=request.user)
    orders = Order.objects.filter(
        delivery_spot__woreda=woreda
    ).select_related('customer__user', 'delivery_spot').order_by('-created_at')
    
    context = {
        'woreda': woreda,
        'orders': orders,
    }
    return render(request, 'core/woreda/order_report.html', context)

# Customer Views
@login_required
@customer_required
def customer_orders(request):
    customer = get_object_or_404(Customer, user=request.user)
    orders = Order.objects.filter(
        customer=customer
    ).select_related('delivery_spot').prefetch_related('orderitem_set__product').order_by('-created_at')
    
    context = {
        'customer': customer,
        'orders': orders,
        'now': timezone.now(),
    }
    return render(request, 'core/customer/orders.html', context)

@login_required
@customer_required
def customer_profile(request):
    customer = get_object_or_404(Customer, user=request.user)
    
    if request.method == 'POST':
        user_form = CustomUserCreationForm(request.POST, request.FILES, instance=request.user)
        customer_form = CustomerForm(request.POST, instance=customer)
        
        if user_form.is_valid() and customer_form.is_valid():
            user_form.save()
            customer_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('customer_profile')
    else:
        user_form = CustomUserCreationForm(instance=request.user)
        customer_form = CustomerForm(instance=customer)
    
    context = {
        'customer': customer,
        'user_form': user_form,
        'form': customer_form,
    }
    return render(request, 'core/customer/profile.html', context)

# Common Views
@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was successfully updated!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'core/change_password.html', {'form': form})

# API Views for AJAX calls
@login_required
def get_customers_by_delivery_spot(request):
    delivery_spot_id = request.GET.get('delivery_spot_id')
    if delivery_spot_id:
        customers = Customer.objects.filter(
            delivery_spot_id=delivery_spot_id
        ).select_related('user')
        customer_list = list(customers.values('id', 'user__first_name', 'user__last_name', 'user__phone', 'nfc_id'))
        return JsonResponse(customer_list, safe=False)
    return JsonResponse([], safe=False)

@login_required
def get_product_price(request):
    product_id = request.GET.get('product_id')
    if product_id:
        try:
            product = Product.objects.get(id=product_id)
            return JsonResponse({'price': float(product.price)})
        except Product.DoesNotExist:
            return JsonResponse({'error': 'Product not found'}, status=404)
    return JsonResponse({'error': 'Product ID required'}, status=400)

# Export Views
@login_required
@admin_required
def export_orders_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="orders_report.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Order ID', 'Customer', 'Phone', 'Delivery Spot', 'Total Amount', 'Status', 'Created Date', 'Deadline'])
    
    orders = Order.objects.select_related('customer__user', 'delivery_spot').all()
    for order in orders:
        writer.writerow([
            order.id,
            order.customer.user.get_full_name(),
            order.customer.user.phone,
            order.delivery_spot.name,
            order.total_amount,
            order.get_status_display(),
            order.created_at.strftime('%Y-%m-%d'),
            order.deadline.strftime('%Y-%m-%d'),
        ])
    
    return response

@login_required
@admin_required
def export_stock_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="stock_report.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Product', 'Delivery Spot', 'Quantity', 'Unit', 'Last Updated'])
    
    stocks = Stock.objects.select_related('product', 'delivery_spot').all()
    for stock in stocks:
        writer.writerow([
            stock.product.name,
            stock.delivery_spot.name,
            stock.quantity,
            stock.product.get_unit_display(),
            stock.last_updated.strftime('%Y-%m-%d %H:%M'),
        ])
    
    return response