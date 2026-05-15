import pytest
import json
import os
from backend.settings_manager import SettingsManager

class TestSettingsManager:
    """Тести для менеджера налаштувань"""
    
    def test_initialization(self, temp_csv_file):
        """Тест ініціалізації SettingsManager"""
        settings_file = temp_csv_file.replace('.csv', '.json')
        manager = SettingsManager(settings_file=settings_file)
        
        assert manager.settings_file.name == os.path.basename(settings_file)
        assert manager.default_settings is not None
    
    def test_ensure_settings_file_creates_file(self, temp_csv_file):
        """Тест створення файлу налаштувань"""
        settings_file = temp_csv_file.replace('.csv', '.json')
        if os.path.exists(settings_file):
            os.unlink(settings_file)
        
        manager = SettingsManager(settings_file=settings_file)
        
        assert os.path.exists(settings_file)
        
        with open(settings_file, 'r') as f:
            settings = json.load(f)
            assert 'battery_capacity' in settings
    
    def test_load_settings_returns_dict(self, temp_csv_file):
        """Тест завантаження налаштувань"""
        settings_file = temp_csv_file.replace('.csv', '.json')
        manager = SettingsManager(settings_file=settings_file)
        
        settings = manager.load_settings()
        
        assert isinstance(settings, dict)
        assert 'battery_capacity' in settings
        assert 'max_charge_rate' in settings
    
    def test_save_settings(self, temp_csv_file):
        """Тест збереження налаштувань"""
        settings_file = temp_csv_file.replace('.csv', '.json')
        manager = SettingsManager(settings_file=settings_file)
        
        new_settings = {
            'battery_capacity': 15.0,
            'max_charge_rate': 7.0,
            'max_discharge_rate': 6.0,
            'algorithm': 'advanced'
        }
        
        manager.save_settings(new_settings)
        
        loaded = manager.load_settings()
        assert loaded['battery_capacity'] == 15.0
        assert loaded['max_charge_rate'] == 7.0
        assert loaded['max_discharge_rate'] == 6.0
        assert loaded['algorithm'] == 'advanced'
    
    def test_update_setting(self, temp_csv_file):
        """Тест оновлення окремого параметра"""
        settings_file = temp_csv_file.replace('.csv', '.json')
        manager = SettingsManager(settings_file=settings_file)
        
        manager.update_setting('battery_capacity', 20.0)
        
        settings = manager.load_settings()
        assert settings['battery_capacity'] == 20.0
    
    def test_settings_merge_with_defaults(self, temp_csv_file):
        """Тест злиття з налаштуваннями за замовчуванням"""
        settings_file = temp_csv_file.replace('.csv', '.json')
        manager = SettingsManager(settings_file=settings_file)
        
        # Зберігаємо тільки часткові налаштування
        partial_settings = {'battery_capacity': 12.0}
        manager.save_settings(partial_settings)
        
        loaded = manager.load_settings()
        
        # Всі default налаштування мають бути присутні
        for key in manager.default_settings:
            assert key in loaded
    
    def test_value_type_conversion(self, temp_csv_file):
        """Тест конвертації типів значень"""
        settings_file = temp_csv_file.replace('.csv', '.json')
        manager = SettingsManager(settings_file=settings_file)
        
        settings = {
            'battery_capacity': '15.5',
            'max_charge_rate': '7',
            'email_alerts': 'true'
        }
        
        manager.save_settings(settings)
        loaded = manager.load_settings()
        
        assert isinstance(loaded['battery_capacity'], float)
        assert isinstance(loaded['max_charge_rate'], float)
        assert isinstance(loaded['email_alerts'], bool)