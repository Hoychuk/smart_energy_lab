import pytest
import os
import pandas as pd
from datetime import datetime, timedelta
from backend.data_collector_module import DataCollector

class TestDataCollector:
    """Тести для модуля збору даних"""
    
    def test_initialization(self, temp_csv_file):
        """Тест ініціалізації DataCollector"""
        collector = DataCollector(data_file=temp_csv_file)
        
        assert collector.sensors is not None
        assert 'solar_power' in collector.sensors
        assert 'wind_power' in collector.sensors
        assert 'consumption' in collector.sensors
        assert 'battery_level' in collector.sensors
        assert collector.data_file == temp_csv_file
        
    def test_initialize_data_file_creates_file(self, temp_csv_file):
        """Тест створення файлу даних"""
        if os.path.exists(temp_csv_file):
            os.unlink(temp_csv_file)
        
        collector = DataCollector(data_file=temp_csv_file)
        
        assert os.path.exists(temp_csv_file)
        
        df = pd.read_csv(temp_csv_file)
        expected_columns = ['timestamp', 'solar_power', 'wind_power', 'consumption', 'battery_level']
        assert all(col in df.columns for col in expected_columns)
    
    def test_generate_sensor_data_returns_valid_data(self):
        """Тест генерації даних сенсорів"""
        collector = DataCollector()
        data = collector._generate_sensor_data()
        
        assert 'timestamp' in data
        assert 'solar_power' in data
        assert 'wind_power' in data
        assert 'consumption' in data
        assert 'battery_level' in data
        
        # Перевірка діапазонів значень
        assert 0 <= data['solar_power'] <= 5000
        assert 0 <= data['wind_power'] <= 3000
        assert 1000 <= data['consumption'] <= 6000
        assert 0 <= data['battery_level'] <= 100
    
    def test_read_sensor_data_returns_dict(self):
        """Тест читання даних з сенсорів"""
        collector = DataCollector()
        data = collector.read_sensor_data()
        
        assert isinstance(data, dict)
        assert len(data) == 5
    
    # def test_append_to_data_file(self, temp_csv_file):
    #     """Тест додавання даних до файлу"""
    #     collector = DataCollector(data_file=temp_csv_file)
        
    #     test_data = {
    #         'timestamp': datetime.now(),
    #         'solar_power': 1000,
    #         'wind_power': 500,
    #         'consumption': 2000,
    #         'battery_level': 50
    #     }
        
    #     collector._append_to_data_file(test_data)
        
    #     df = pd.read_csv(temp_csv_file)
    #     assert len(df) == 1
        
    # def test_hourly_data_writer(self, temp_csv_file):
    #     """Тест погодинного запису даних"""
    #     collector = DataCollector(data_file=temp_csv_file)
    #     collector.last_update_time = datetime.now() - timedelta(hours=2)
        
    #     collector.hourly_data_writer()
        
    #     df = pd.read_csv(temp_csv_file)
    #     assert len(df) == 1

    def test_sensor_data_ranges(self):
        """Тест, що всі генеровані дані знаходяться в допустимих межах"""
        collector = DataCollector()
        
        for _ in range(100):
            data = collector._generate_sensor_data()
            assert 0 <= data['solar_power'] <= 5000, f"Solar power out of range: {data['solar_power']}"
            assert 0 <= data['wind_power'] <= 3000, f"Wind power out of range: {data['wind_power']}"
            assert 1000 <= data['consumption'] <= 6000, f"Consumption out of range: {data['consumption']}"
            assert 0 <= data['battery_level'] <= 100, f"Battery level out of range: {data['battery_level']}"

    # def test_solar_power_daily_pattern(self):
    #     """Тест, що сонячна генерація має добовий патерн"""
    #     collector = DataCollector()
        
    #     solar_at_night = []
    #     solar_at_day = []
        
    #     for hour in range(24):
    #         # Мокаємо час
    #         original_now = datetime.now
    #         datetime.now = lambda: datetime(2024, 6, 15, hour, 0, 0)
            
    #         data = collector._generate_sensor_data()
    #         if 6 <= hour <= 18:
    #             solar_at_day.append(data['solar_power'])
    #         else:
    #             solar_at_night.append(data['solar_power'])
            
    #         datetime.now = original_now
        
    #     assert max(solar_at_day) > max(solar_at_night), "Day solar power should be higher than night"