import requests
from django.conf import settings

def send_sms(phone_number, message):
    """
    Send SMS using GeezSMS API
    """
    try:
        # GeezSMS API configuration
        api_key = settings.GEEZSMS_API_KEY
        sender_id = settings.GEEZSMS_SENDER_ID
        
        url = "https://api.geezsms.com/api/v1/sms/send"
        payload = {
            "api_key": api_key,
            "sender_id": sender_id,
            "message": message,
            "phone": phone_number
        }
        
        response = requests.post(url, json=payload)
        return response.status_code == 200
    except Exception as e:
        print(f"SMS sending failed: {e}")
        return False

def calculate_order_total(order):
    """
    Calculate total amount for an order
    """
    total = 0
    for item in order.orderitem_set.all():
        total += item.quantity * item.unit_price
    return total