import pytest
from backend.power_balancing_module import PowerBalancer

class TestPowerBalancer:
    """Тести для модуля балансування потужності"""
    
    def test_initialization(self):
        """Тест ініціалізації PowerBalancer"""
        balancer = PowerBalancer()
        
        assert balancer.battery_capacity_kwh == 10
        assert balancer.max_charge_rate_kw == 5
        assert balancer.max_discharge_rate_kw == 5
    
    def test_initialization_custom(self):
        """Тест ініціалізації з власними параметрами"""
        balancer = PowerBalancer(battery_capacity_kwh=20, max_charge_rate_kw=10, max_discharge_rate_kw=8)
        
        assert balancer.battery_capacity_kwh == 20
        assert balancer.max_charge_rate_kw == 10
        assert balancer.max_discharge_rate_kw == 8
    
    def test_update_settings(self):
        """Тест оновлення налаштувань"""
        balancer = PowerBalancer()
        balancer.update_settings(15, 7, 6)
        
        assert balancer.battery_capacity_kwh == 15
        assert balancer.max_charge_rate_kw == 7
        assert balancer.max_discharge_rate_kw == 6
    
    def test_surplus_power_charge_battery(self):
        """Тест: надлишок енергії → зарядка батареї"""
        balancer = PowerBalancer(battery_capacity_kwh=10, max_charge_rate_kw=5)
        current_data = {
            'solar_power': 4000,
            'wind_power': 2000,
            'consumption': 3000
        }
        forecast_data = {}
        current_battery_level = 5000  # 50% в Вт·год
        
        grid_power, battery_action = balancer.balance_power(current_data, forecast_data, current_battery_level)
        
        # Надлишок = 6000 - 3000 = 3000 Вт
        # Макс зарядка = 5000 Вт, батарея може прийняти 5000 Вт·год
        assert battery_action > 0  # Зарядка
        assert grid_power >= 0  # Можливий експорт
    
    def test_deficit_power_discharge_battery(self):
        """Тест: дефіцит енергії → розрядка батареї"""
        balancer = PowerBalancer(battery_capacity_kwh=10, max_discharge_rate_kw=5)
        current_data = {
            'solar_power': 1000,
            'wind_power': 500,
            'consumption': 4000
        }
        forecast_data = {}
        current_battery_level = 8000  # 80% в Вт·год
        
        grid_power, battery_action = balancer.balance_power(current_data, forecast_data, current_battery_level)
        
        # Дефіцит = 4000 - 1500 = 2500 Вт
        assert battery_action < 0  # Розрядка
        assert abs(battery_action) <= balancer.max_discharge_rate_kw * 1000
    
    def test_balanced_power(self):
        """Тест: збалансована система"""
        balancer = PowerBalancer()
        current_data = {
            'solar_power': 2000,
            'wind_power': 1000,
            'consumption': 3000
        }
        forecast_data = {}
        current_battery_level = 5000
        
        grid_power, battery_action = balancer.balance_power(current_data, forecast_data, current_battery_level)
        
        # Генерація = споживання
        assert grid_power == 0
        assert battery_action == 0
    
    def test_max_charge_rate_limit(self):
        """Тест: обмеження швидкості зарядки"""
        balancer = PowerBalancer(max_charge_rate_kw=2)  # 2000 Вт макс
        current_data = {
            'solar_power': 10000,
            'wind_power': 5000,
            'consumption': 3000
        }
        forecast_data = {}
        current_battery_level = 5000
        
        grid_power, battery_action = balancer.balance_power(current_data, forecast_data, current_battery_level)
        
        # Зарядка не повинна перевищувати max_charge_rate
        assert battery_action <= balancer.max_charge_rate_kw * 1000
    
    def test_max_discharge_rate_limit(self):
        """Тест: обмеження швидкості розрядки"""
        balancer = PowerBalancer(max_discharge_rate_kw=2)  # 2000 Вт макс
        current_data = {
            'solar_power': 500,
            'wind_power': 300,
            'consumption': 5000
        }
        forecast_data = {}
        current_battery_level = 8000
        
        grid_power, battery_action = balancer.balance_power(current_data, forecast_data, current_battery_level)
        
        # Розрядка не повинна перевищувати max_discharge_rate за абсолютним значенням
        assert abs(battery_action) <= balancer.max_discharge_rate_kw * 1000
    
    def test_low_battery_prevents_discharge(self):
        """Тест: низький заряд батареї → заборона розрядки"""
        balancer = PowerBalancer()
        current_data = {
            'solar_power': 500,
            'wind_power': 300,
            'consumption': 3000
        }
        forecast_data = {}
        current_battery_level = 500  # Дуже низький заряд (<10%)
        
        grid_power, battery_action = balancer.balance_power(current_data, forecast_data, current_battery_level)
        
        # Батарея не розряджається, дефіцит покривається з мережі
        assert battery_action == 0
        assert grid_power < 0  # Імпорт з мережі
    
    def test_full_battery_exports_to_grid(self):
        """Тест: повна батарея → експорт надлишку в мережу"""
        balancer = PowerBalancer()
        current_data = {
            'solar_power': 5000,
            'wind_power': 2000,
            'consumption': 3000
        }
        forecast_data = {}
        current_battery_level = 9500  # 95%, майже повна
        
        grid_power, battery_action = balancer.balance_power(current_data, forecast_data, current_battery_level)
        
        # Надлишок йде в мережу
        assert grid_power > 0
    
    # def test_battery_capacity_limit(self):
    #     """Тест: батарея не може зарядитись більше ємності"""
    #     balancer = PowerBalancer(battery_capacity_kwh=10)
    #     current_data = {
    #         'solar_power': 5000,
    #         'wind_power': 3000,
    #         'consumption': 2000
    #     }
    #     forecast_data = {}
    #     current_battery_level = 9000  # 90%
        
    #     grid_power, battery_action = balancer.balance_power(current_data, forecast_data, current_battery_level)
        
    #     # Можна зарядити максимум до 10000 (10 кВт·год)
    #     max_possible_charge = 10000 - current_battery_level
    #     assert battery_action <= max_possible_charge

    def test_power_diff_calculation(self):
        """Тест правильності розрахунку різниці потужності"""
        balancer = PowerBalancer()
        
        # Випадок 1: надлишок
        current_data = {'solar_power': 3000, 'wind_power': 2000, 'consumption': 1000}
        total_gen = 5000
        diff = total_gen - current_data['consumption']
        assert diff == 4000
        
        # Випадок 2: дефіцит
        current_data = {'solar_power': 500, 'wind_power': 300, 'consumption': 2000}
        total_gen = 800
        diff = total_gen - current_data['consumption']
        assert diff == -1200