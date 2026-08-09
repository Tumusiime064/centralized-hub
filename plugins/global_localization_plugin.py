# plugins/global_localization_plugin.py
import os
import json

class GlobalLocalizationManager:
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), '../data')
        os.makedirs(self.data_dir, exist_ok=True)
        self.loc_file = os.path.join(self.data_dir, 'global_localization.json')
        self.initialize_localization()

    def initialize_localization(self):
        if not os.path.exists(self.loc_file):
            initial_data = {
                "supported_languages": [
                    {"code": "en", "name": "English"},
                    {"code": "es", "name": "Español"},
                    {"code": "fr", "name": "Français"},
                    {"code": "zh", "name": "中文 (Chinese)"},
                    {"code": "ar", "name": "العربية (Arabic)"},
                    {"code": "sw", "name": "Kiswahili"}
                ],
                "currencies": [
                    {"code": "USD", "symbol": "$", "rate": 1.0},
                    {"code": "EUR", "symbol": "€", "rate": 0.92},
                    {"code": "GBP", "symbol": "£", "rate": 0.78},
                    {"code": "UGX", "symbol": "USh", "rate": 3700.0},
                    {"code": "JPY", "symbol": "¥", "rate": 155.0}
                ],
                "global_markets": [
                    "Africa & Middle East", "North America", "Latin America", 
                    "Europe", "Asia-Pacific", "Oceania"
                ]
            }
            with open(self.loc_file, 'w') as f:
                json.dump(initial_data, f, indent=4)

    def get_localization_data(self):
        if os.path.exists(self.loc_file):
            with open(self.loc_file, 'r') as f:
                return json.load(f)
        return {"supported_languages": [], "currencies": [], "global_markets": []}

def register_plugin():
    manager = GlobalLocalizationManager()
    data = manager.get_localization_data()
    print(f"Global Localization Loaded. Supported Languages: {len(data.get('supported_languages', []))}, Currencies: {len(data.get('currencies', []))}")
