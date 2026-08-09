# plugins/subscription_plugin.py
import os
import json

class SubscriptionManager:
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), '../data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.sub_file = os.path.join(self.data_dir, 'subscriptions.json')
        self.initialize_subscriptions()

    def initialize_subscriptions(self):
        if not os.path.exists(self.sub_file):
            initial_data = {
                "pricing_tiers": [
                    {"name": "Starter", "price": 29.00, "billing": "monthly", "features": "Basic Dashboard & Reports"},
                    {"name": "Pro Business", "price": 99.00, "billing": "monthly", "features": "Full Analytics & API Access"},
                    {"name": "Enterprise", "price": 499.00, "billing": "annual", "features": "Dedicated Support & Security Suite"}
                ],
                "active_subscriptions": [
                    {"user": "Moses", "tier": "Enterprise", "status": "Active", "renewal": "2027-01-15"},
                    {"user": "Sarah", "tier": "Pro Business", "status": "Active", "renewal": "2026-11-20"},
                    {"user": "Geofrey", "tier": "Starter", "status": "Active", "renewal": "2026-10-05"}
                ]
            }
            with open(self.sub_file, 'w') as f:
                json.dump(initial_data, f, indent=4)

    def get_subscription_data(self):
        if os.path.exists(self.sub_file):
            with open(self.sub_file, 'r') as f:
                return json.load(f)
        return {"pricing_tiers": [], "active_subscriptions": []}

def register_plugin():
    manager = SubscriptionManager()
    data = manager.get_subscription_data()
    print(f"Subscription Module Loaded. Active Plans: {len(data.get('active_subscriptions', []))}")
