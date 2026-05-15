import json
import os
from pathlib import Path

class SettingsManager:
    def __init__(self, settings_file='settings.json'):
        self.settings_file = Path(settings_file)
        self.default_settings = {
    'battery_capacity': 10.0,
    'max_charge_rate': 5.0,
    'max_discharge_rate': 5.0,
    'min_battery_level': 20,
    'max_battery_level': 95,
    'algorithm': 'basic',
    'priority': 'renewable_first',
    'email_alerts': False,
    'alert_threshold': 20,
    'alert_email': '',
    'grid_export_enabled': True,
    'grid_import_enabled': True,
    'predictive_balancing': False,
    'emergency_mode': False,
    'auto_report': False,
    'electricity_tariff': 4.5,
    'sell_tariff': 3.2,
    'peak_discharge': 'enabled',
    'peak_hours': '17:00-21:00'
}
        self._ensure_settings_file()

    def _ensure_settings_file(self):
        """Створити файл налаштувань із значеннями за замовчуванням, якщо він не існує"""
        if not self.settings_file.exists():
            self.save_settings(self.default_settings)

    def load_settings(self):
        """Завантажити налаштування з JSON-файлу"""
        try:
            with open(self.settings_file, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
                # Перевірка та об'єднання з налаштуваннями за замовчуванням
                return {**self.default_settings, **loaded}
        except (FileNotFoundError, json.JSONDecodeError):
            return self.default_settings

    def save_settings(self, settings):
        """Зберегти налаштування у JSON-файл"""
        validated = {}
        # Перевірка і приведення значень
        for key, default_val in self.default_settings.items():
            val = settings.get(key, default_val)
            if isinstance(default_val, float):
                validated[key] = float(val)
            elif isinstance(default_val, bool):
                validated[key] = bool(val)
            elif isinstance(default_val, int):
                validated[key] = int(val)
            else:
                validated[key] = val

        with open(self.settings_file, 'w', encoding='utf-8') as f:
            json.dump(validated, f, indent=4)

    def update_setting(self, key, value):
        """Оновити окремий параметр та зберегти"""
        settings = self.load_settings()
        settings[key] = value
        self.save_settings(settings)
