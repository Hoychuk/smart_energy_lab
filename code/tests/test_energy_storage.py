import pytest
from backend.energy_storage_managment import BatteryManager

class TestBatteryManager:
    """Тести для менеджера батареї"""
    
    def test_initialization_default(self):
        """Тест ініціалізації з параметрами за замовчуванням"""
        battery = BatteryManager()
        
        assert battery.capacity_kwh == 10
        assert battery.current_level == 10 * 1000 * 0.5  # 50% від ємності
    
    def test_initialization_custom_capacity(self):
        """Тест ініціалізації з власною ємністю"""
        battery = BatteryManager(capacity_kwh=20)
        
        assert battery.capacity_kwh == 20
        assert battery.current_level == 20 * 1000 * 0.5
    
    def test_charging(self):
        """Тест заряджання батареї"""
        battery = BatteryManager(capacity_kwh=10)
        initial_level = battery.current_level
        
        # Заряджаємо 1000 Вт протягом 1 години
        new_level = battery.update_battery_level(1000, 1)
        
        # З урахуванням ККД 95%
        expected_change = 1000 * 1 * 0.95
        assert new_level == min(initial_level + expected_change, battery.capacity_kwh * 1000)
    
    def test_discharging(self):
        """Тест розряджання батареї"""
        battery = BatteryManager(capacity_kwh=10)
        battery.current_level = 5000  # Встановлюємо 50% заряду
        initial_level = battery.current_level
        
        # Розряджаємо 1000 Вт протягом 1 години
        new_level = battery.update_battery_level(-1000, 1)
        
        # З урахуванням ККД 95%
        expected_change = -1000 * 1 / 0.95
        assert new_level == max(initial_level + expected_change, 0)
    
    def test_cannot_overcharge(self):
        """Тест, що батарею не можна перезарядити"""
        battery = BatteryManager(capacity_kwh=10)
        battery.current_level = 9500  # 95% заряду
        
        new_level = battery.update_battery_level(5000, 1)  # Надмірна зарядка
        
        # Рівень не повинен перевищувати ємність
        assert new_level <= battery.capacity_kwh * 1000
    
    def test_cannot_over_discharge(self):
        """Тест, що батарею не можна повністю розрядити нижче нуля"""
        battery = BatteryManager(capacity_kwh=10)
        battery.current_level = 500  # Дуже низький заряд
        
        new_level = battery.update_battery_level(-1000, 1)  # Спроба розрядити
        
        # Рівень не повинен бути нижче 0
        assert new_level >= 0
    
    def test_charging_efficiency(self):
        """Тест ефективності заряджання"""
        battery = BatteryManager(capacity_kwh=10)
        battery.current_level = 0
        
        new_level = battery.update_battery_level(1000, 1)
        
        # З 1000 Вт * 1 год = 1000 Вт·год, з ККД 95% має отримати 950
        assert new_level == 950
    
    def test_discharging_efficiency(self):
        """Тест ефективності розряджання"""
        battery = BatteryManager(capacity_kwh=10)
        battery.current_level = 1000
        
        new_level = battery.update_battery_level(-950, 1)
        
        # Для отримання 950 Вт·год потрібно взяти 1000 з батареї
        # (950 = 1000 / 0.95)
        assert new_level == 0

    def test_multiple_cycles(self):
        """Тест кількох циклів заряд/розряд"""
        battery = BatteryManager(capacity_kwh=10)
        
        # Цикл зарядки
        battery.update_battery_level(2000, 1)
        assert battery.current_level > 0
        
        # Цикл розрядки
        battery.update_battery_level(-1000, 1)
        assert battery.current_level >= 0