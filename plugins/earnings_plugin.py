# plugins/earnings_plugin.py
import os
import json

class UserEarningsManager:
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), '../data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.earnings_file = os.path.join(self.data_dir, 'user_earnings.json')
        self.initialize_earnings()

    def initialize_earnings(self):
        if not os.path.exists(self.earnings_file):
            initial_data = {
                "total_payouts_distributed": 14500.00,
                "user_balances": [
                    {"name": "Moses", "role": "Administrator", "earned": 5200.00, "status": "Ready for Payout"},
                    {"name": "Sarah", "role": "Global Partner", "earned": 4100.00, "status": "Ready for Payout"},
                    {"name": "Geofrey", "role": "Operations Manager", "earned": 2800.00, "status": "Processing"},
                    {"name": "Eddy", "role": "Developer", "earned": 2400.00, "status": "Ready for Payout"}
                ]
            }
            with open(self.earnings_file, 'w') as f:
                json.dump(initial_data, f, indent=4)

    def get_earnings_data(self):
        if os.path.exists(self.earnings_file):
            with open(self.earnings_file, 'r') as f:
                return json.load(f)
        return {"total_payouts_distributed": 0, "user_balances": []}

def register_plugin():
    manager = UserEarningsManager()
    data = manager.get_earnings_data()
    print(f"User Earnings Module Loaded. Total Payouts: ${data.get('total_payouts_distributed', 0):,.2f}")
