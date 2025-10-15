# utils.py
import requests
from django.conf import settings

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
