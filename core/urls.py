from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Authentication
    path('register/', views.register, name='register'),
    path('login/', views.custom_login, name='login'),
    path('logout/', views.custom_logout, name='logout'),
    path('sms-test-page/', views.sms_test_page, name='sms_test_page'),
    # Dashboard
    path('', views.dashboard, name='dashboard'),
    path('test-sms/', views.test_sms, name='test_sms'),
    # Admin management
    path('products/', views.product_management, name='product_management'),
    path('suppliers/', views.supplier_management, name='supplier_management'),
    path('orders/', views.order_management, name='order_management'),
    path('order-management/', views.order_management, name='order_management'),
    
    path('api/delivery-spot-customers/<int:delivery_spot_id>/', views.delivery_spot_customers_api, name='delivery_spot_customers_api'),
    path('create-bulk-orders/', views.create_bulk_orders, name='create_bulk_orders'),
    path('assign-order/<int:order_id>/', views.assign_order, name='assign_order'),  # Make sure t
    path('customers/', views.customer_management, name='customer_management'),
    path('customers/add/', views.add_customer_ajax, name='add_customer_ajax'),  # Add this line
    path('customers/view/<int:customer_id>/', views.view_customer, name='view_customer'),
    path('customers/edit/<int:customer_id>/', views.edit_customer, name='edit_customer'),
    path('customers/update/<int:customer_id>/', views.update_customer, name='update_customer'),
    path('customers/delete/<int:customer_id>/', views.delete_customer, name='delete_customer'),
    path('agents/', views.agent_management, name='agent_management'),
    path('purchases/', views.purchase_management, name='purchase_management'),
    # Purchase management   
    path('purchases/add/', views.add_purchase, name='add_purchase'),
    path('purchases/edit/<int:purchase_id>/', views.edit_purchase, name='edit_purchase'),
    path('purchases/delete/<int:purchase_id>/', views.delete_purchase, name='delete_purchase'),
    path('stock-report/', views.stock_report, name='stock_report'),
    path('transactions/view/', views.view_transactions_api, name='view_transactions_api'),
    path('order-report/', views.order_report, name='order_report'),
    
    # Agent URLs
    path('agent/orders/', views.agent_orders, name='agent_orders'),
    path('agent/nfc-verification/', views.nfc_verification, name='nfc_verification'),
    
    # Add this temporary debug URL
    path('debug-url-test/<int:order_id>/', views.debug_url_test, name='debug_url_test'),
    
    path('agent/complete-order/<int:order_id>/', views.complete_order, name='complete_order'),
    path('agent/order-history/', views.order_history, name='order_history'),
   
    path('agent/stock-report/', views.agent_stock_report, name='agent_stock_report'),
    path('agent/transaction-report/', views.agent_transaction_report, name='agent_transaction_report'),
    
    # Woreda URLs
    path('woreda/dashboard/', views.woreda_dashboard, name='woreda_dashboard'),
    path('woreda/stock-report/', views.woreda_stock_report, name='woreda_stock_report'),
    path('woreda/transaction-report/', views.woreda_transaction_report, name='woreda_transaction_report'),
    path('woreda/order-report/', views.woreda_order_report, name='woreda_order_report'),
    
    # Customer URLs
    path('customer/orders/', views.customer_orders, name='customer_orders'),
    path('customer/profile/', views.customer_profile, name='customer_profile'),
    #supplier profile
    path('suppliers/', views.supplier_management, name='supplier_management'),
    path('suppliers/edit/<int:supplier_id>/', views.edit_supplier, name='edit_supplier'),
    path('suppliers/delete/<int:supplier_id>/', views.delete_supplier, name='delete_supplier'),
    # Common URLs
    path('change-password/', views.change_password, name='change_password'),
]
