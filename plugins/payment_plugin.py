# plugins/payment_plugin.py
import os
import uuid
import requests as http_requests

class PaymentGatewayManager:
    def __init__(self):
        # Use your live or test secret key from your payment provider dashboard
        self.secret_key = os.environ.get('PAYSTACK_SECRET_KEY', 'sk_test_your_key_here')
        self.base_url = 'https://api.paystack.co'

    def initialize_transaction(self, email, amount_usd):
        # Convert USD to cents/smallest currency unit or handle local currency
        amount_kobo = int(amount_usd * 100)
        reference = 'license_' + uuid.uuid4().hex[:12]
        
        headers = {
            'Authorization': f'Bearer {self.secret_key}',
            'Content-Type': 'application/json'
        }
        payload = {
            'email': email,
            'amount': amount_kobo,
            'reference': reference,
            'callback_url': 'http://127.0.0.1:5000/payment/callback'
        }
        
        response = http_requests.post(f'{self.base_url}/transaction/initialize', json=payload, headers=headers)
        return response.json()

    def verify_transaction(self, reference):
        headers = {
            'Authorization': f'Bearer {self.secret_key}'
        }
        response = http_requests.get(f'{self.base_url}/transaction/verify/{reference}', headers=headers)
        return response.json()

def register_plugin():
    print("Payment Gateway Module Loaded Successfully.")
