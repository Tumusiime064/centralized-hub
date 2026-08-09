# plugins/sales_tracker_plugin.py
import os
import json
from datetime import datetime

class GlobalSalesTracker:
    """Manages global business transactions, revenue metrics, and sales logs."""
    
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), '../data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.ledger_file = os.path.join(self.data_dir, 'sales_ledger.json')
        self.initialize_ledger()

    def initialize_ledger(self):
        if not os.path.exists(self.ledger_file):
            initial_data = {
                "total_revenue": 125000.00,
                "active_regions": ["Africa", "North America", "Europe", "Asia"],
                "recent_transactions": [
                    {"id": "TXN-001", "item": "Mega Hub Enterprise License", "amount": 50000.0, "region": "Africa"},
                    {"id": "TXN-002", "item": "Cloud Backup Bundle", "amount": 25000.0, "region": "Europe"},
                    {"id": "TXN-003", "item": "Security Audit Suite", "amount": 50000.0, "region": "North America"}
                ]
            }
            with open(self.ledger_file, 'w') as f:
                json.dump(initial_data, f, indent=4)

    def get_ledger_data(self):
        if os.path.exists(self.ledger_file):
            with open(self.ledger_file, 'r') as f:
                return json.load(f)
        return {}

def register_plugin():
    tracker = GlobalSalesTracker()
    data = tracker.get_ledger_data()
    print(f"Global Sales Tracker Loaded. Total Revenue: ${data.get('total_revenue', 0):,.2f}")
