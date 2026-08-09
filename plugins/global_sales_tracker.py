# plugins/global_sales_tracker.py
import os
import json

class GlobalSalesTracker:
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), '../data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.sales_file = os.path.join(self.data_dir, 'global_sales.json')
        self.initialize_sales()

    def initialize_sales(self):
        if not os.path.exists(self.sales_file):
            initial_data = {
                "total_global_sales": 150000.00,
                "developer_revenue": 90000.00,
                "user_payout_pool": 60000.00,
                "active_regions": ["Africa", "North America", "Europe", "Asia"],
                "recent_sales": [
                    {"id": "SALE-101", "item": "Global Enterprise Hub License", "region": "Africa", "amount": 50000.00, "dev_cut": 30000.00, "user_pool": 20000.00},
                    {"id": "SALE-102", "item": "Cloud Backup & Security Bundle", "region": "Europe", "amount": 25000.00, "dev_cut": 15000.00, "user_pool": 10000.00},
                    {"id": "SALE-103", "item": "SaaS Pro Business Subscription", "region": "North America", "amount": 75000.00, "dev_cut": 45000.00, "user_pool": 30000.00}
                ]
            }
            with open(self.sales_file, 'w') as f:
                json.dump(initial_data, f, indent=4)

    def get_sales_data(self):
        if os.path.exists(self.sales_file):
            with open(self.sales_file, 'r') as f:
                return json.load(f)
        return {"total_global_sales": 0, "developer_revenue": 0, "user_payout_pool": 0, "recent_sales": []}

def register_plugin():
    tracker = GlobalSalesTracker()
    data = tracker.get_sales_data()
    print(f"Global Sales Tracker Loaded. Total Global Sales: ${data.get('total_global_sales', 0):,.2f}")
