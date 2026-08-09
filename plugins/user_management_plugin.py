# plugins/user_management_plugin.py
import os
import json

class UserManagementSystem:
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), '../data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.users_file = os.path.join(self.data_dir, 'users_ledger.json')
        self.initialize_users()

    def initialize_users(self):
        if not os.path.exists(self.users_file):
            initial_data = {
                "total_users": 4,
                "users_list": [
                    {"id": "USR-001", "name": "Moses", "role": "Administrator", "status": "Active"},
                    {"id": "USR-002", "name": "Sarah", "role": "Global Partner", "status": "Active"},
                    {"id": "USR-003", "name": "Geofrey", "role": "Operations Manager", "status": "Active"},
                    {"id": "USR-004", "name": "Eddy", "role": "Developer", "status": "Active"}
                ]
            }
            with open(self.users_file, 'w') as f:
                json.dump(initial_data, f, indent=4)

    def get_users_data(self):
        if os.path.exists(self.users_file):
            with open(self.users_file, 'r') as f:
                return json.load(f)
        return {"total_users": 0, "users_list": []}

def register_plugin():
    ums = UserManagementSystem()
    data = ums.get_users_data()
    print(f"User Management Plugin Loaded. Total Registered Users: {data.get('total_users', 0)}")
