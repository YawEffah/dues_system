import requests
from django.conf import settings

PAYSTACK_SECRET_KEY = settings.PAYSTACK_SECRET_KEY
PAYSTACK_PUBLIC_KEY = settings.PAYSTACK_PUBLIC_KEY
BASE_URL = "https://api.paystack.co"

def initialize_payment(email, amount, reference, callback_url):
    url = f"{BASE_URL}/transaction/initialize"
    headers = {
        "Authorization": f"Bearer {PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }
    data = {
        "email": email,
        "amount": int(amount * 100),  # Paystack uses kobo (multiply by 100)
        "reference": reference,
        "callback_url": callback_url,
    }
    
    response = requests.post(url, headers=headers, json=data)
    return response.json()


def verify_payment(reference):
    """
    Verify Paystack payment status
    """
    url = f"{BASE_URL}/transaction/verify/{reference}"
    headers = {
        "Authorization": f"Bearer {PAYSTACK_SECRET_KEY}",
    }
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {
            'status': False,
            'message': str(e)
        }
    



# def verify_payment(reference):
#     url = f"{BASE_URL}/transaction/verify/{reference}"
#     headers = {
#         "Authorization": f"Bearer {PAYSTACK_SECRET_KEY}",
#     }
    
#     response = requests.get(url, headers=headers)
#     return response.json()
