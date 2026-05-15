import pytest
import tempfile
import os
from datetime import datetime, timedelta
import pandas as pd

from backend.data_collector_module import DataCollector
from backend.energy_storage_managment import BatteryManager
from backend.power_balancing_module import PowerBalancer
from backend.forecasting_module import EnergyForecaster
from backend.effectivity import SystemEvaluator

class TestIntegration:
    """Інтеграційні тести системи"""
    
    def test_full_system_flow(self):
        """Тест повного циклу роботи системи"""
        # Ініціалізація компонентів
        data_collector = DataCollector()
        battery_manager = BatteryManager(capacity_kwh=10)
        power_balancer = PowerBalancer()
        
        # Збір даних
        current_data = data_collector.read_sensor_data()
        assert current_data is not None
        
        # Прогнозування
        forecast = {'solar_power': 2000, 'wind_power': 1000, 'consumption': 2500}
        
        # Балансування
        grid_power, battery_action = power_balancer.balance_power(
            current_data, forecast, battery_manager.current_level
        )
        
        assert isinstance(grid_power, (int, float))
        assert isinstance(battery_action, (int, float))
        
        # Оновлення батареї
        new_level = battery_manager.update_battery_level(battery_action, 1/60)
        assert new_level >= 0
        assert new_level <= battery_manager.capacity_kwh * 1000
    
    def test_forecast_and_balance_integration(self, sample_historical_data):
        """Тест інтеграції прогнозування та балансування"""
        # Навчання моделі прогнозування
        forecaster = EnergyForecaster()
        forecaster.train_models(sample_historical_data)
        
        # Прогноз на наступну годину
        next_hour = datetime.now() + timedelta(hours=1)
        forecast = forecaster.predict(next_hour)
        
        # Поточні дані
        current_data = {
            'solar_power': 1500,
            'wind_power': 800,
            'consumption': 2000,
            'timestamp': datetime.now()
        }
        
        # Балансування з прогнозом
        battery_manager = BatteryManager()
        power_balancer = PowerBalancer()
        
        grid_power, battery_action = power_balancer.balance_power(
            current_data, forecast, battery_manager.current_level
        )
        
        # Перевірка, що результати в допустимих межах
        assert -5000 <= grid_power <= 5000
        assert -5000 <= battery_action <= 5000
    
    # def test_data_persistence_integration(self, temp_csv_file):
    #     """Тест збереження та завантаження даних"""
    #     collector = DataCollector(data_file=temp_csv_file)
        
    #     # Генерація та збереження декількох записів
    #     for _ in range(5):
    #         data = collector._generate_sensor_data()
    #         collector._append_to_data_file(data)
        
    #     # Завантаження збережених даних
    #     forecaster = EnergyForecaster()
    #     loaded_data = forecaster.load_historical_data(temp_csv_file)
        
    #     assert loaded_data is not None
    #     assert len(loaded_data) == 5
        
    #     # Перевірка структури даних
    #     expected_columns = ['timestamp', 'solar_power', 'wind_power', 'consumption', 'battery_level']
    #     assert all(col in loaded_data.columns for col in expected_columns)
    
    # def test_end_to_end_scenario(self):
    #     """Наскрізний сценарій роботи системи"""
    #     results = []
        
    #     # Ініціалізація
    #     collector = DataCollector()
    #     battery = BatteryManager(capacity_kwh=10)
    #     balancer = PowerBalancer()
    #     evaluator = SystemEvaluator()
        
    #     # Симуляція роботи протягом 24 годин (з кроком 1 година)
    #     for hour in range(24):
    #         # Отримання даних
    #         current_data = collector._generate_sensor_data()
            
    #         # Просте прогнозування (без ML для тесту)
    #         forecast = {
    #             'solar_power': current_data['solar_power'] * 0.9,
    #             'wind_power': current_data['wind_power'] * 0.9,
    #             'consumption': current_data['consumption'] * 1.1
    #         }
            
    #         # Балансування
    #         grid_power, battery_action = balancer.balance_power(
    #             current_data, forecast, battery.current_level
    #         )
            
    #         # Оновлення батареї
    #         battery.update_battery_level(battery_action, 1)
            
    #         # Збір результатів
    #         results.append({
    #             'hour': hour,
    #             'solar_power': current_data['solar_power'],
    #             'wind_power': current_data['wind_power'],
    #             'consumption': current_data['consumption'],
    #             'grid_power': grid_power,
    #             'battery_action': battery_action,
    #             'battery_level': battery.current_level / (battery.capacity_kwh * 1000) * 100
    #         })
        
    #     # Перевірка результатів
    #     assert len(results) == 24
        
    #     # Батарея ніколи не повинна бути перезаряджена або повністю розряджена
    #     for result in results:
    #         assert 0 <= result['battery_level'] <= 100
        
    #     # Оцінка ефективності
    #     metrics = evaluator.calculate_metrics(results)
        
    #     assert 0 <= metrics['renewable_usage'] <= 1
    #     assert metrics['grid_dependency'] >= 0
    #     assert 0 <= metrics['battery_efficiency'] <= 1
    
    def test_emergency_scenario(self):
        """Тест аварійного сценарію (низька генерація, високе споживання)"""
        battery = BatteryManager(capacity_kwh=10)
        balancer = PowerBalancer()
        
        # Встановлюємо низький заряд батареї
        battery.current_level = 1000  # 10% або менше
        
        current_data = {
            'solar_power': 100,
            'wind_power': 50,
            'consumption': 5000,
            'timestamp': datetime.now()
        }
        
        forecast = {
            'solar_power': 100,
            'wind_power': 50,
            'consumption': 5000
        }
        
        grid_power, battery_action = balancer.balance_power(
            current_data, forecast, battery.current_level
        )
        
        # В аварійній ситуації батарея не повинна розряджатись
        assert battery_action == 0
        
        # Вся недостача повинна покриватись з мережі
        expected_deficit = current_data['consumption'] - (current_data['solar_power'] + current_data['wind_power'])
        assert grid_power == -expected_deficit  # Від'ємне значення означає імпорт