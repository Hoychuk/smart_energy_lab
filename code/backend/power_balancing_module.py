class PowerBalancer:
    def __init__(self, battery_capacity_kwh=10, max_charge_rate_kw=5, max_discharge_rate_kw=5):
        self.battery_capacity_kwh = battery_capacity_kwh
        self.max_charge_rate_kw = max_charge_rate_kw
        self.max_discharge_rate_kw = max_discharge_rate_kw

    def update_settings(self, battery_capacity, max_charge_rate, max_discharge_rate):
        self.battery_capacity_kwh = battery_capacity
        self.max_charge_rate_kw = max_charge_rate
        self.max_discharge_rate_kw = max_discharge_rate
    
    def balance_power(self, current_data, forecast_data, current_battery_level):
        """
        Балансування потужності між генерацією, споживанням і накопиченням
        Повертає: потужність від/до мережі (grid_power), дія батареї (battery_action)
        """
        total_generation = current_data['solar_power'] + current_data['wind_power']
        consumption = current_data['consumption']
        
        # Обчислення різниці потужності
        power_diff = total_generation - consumption
        
        # Ініціалізація змінних
        grid_power = 0
        battery_action = 0  # позитивне значення — зарядка, негативне — розрядка
        
        # Прийняття рішення
        if power_diff > 0:  # Надлишок потужності
            # Обчислити можливу зарядку
            max_charge = min(
                power_diff,
                self.max_charge_rate_kw * 1000,  # переведення у Вт
                (self.battery_capacity_kwh * 1000 - current_battery_level) / 0.95  # з урахуванням ефективності 95%
            )
            
            if current_battery_level < self.battery_capacity_kwh * 1000 * 0.95:  # якщо батарея не повна
                battery_action = max_charge
                grid_power = power_diff - battery_action
            else:
                grid_power = power_diff  # надлишок у мережу
        
        else:  # Дефіцит потужності
            # Обчислити можливу розрядку
            max_discharge = min(
                abs(power_diff),
                self.max_discharge_rate_kw * 1000,
                current_battery_level * 0.95  # з урахуванням ефективності 95%
            )
            
            if current_battery_level > self.battery_capacity_kwh * 1000 * 0.1:  # якщо батарея не пуста
                battery_action = -max_discharge
                grid_power = power_diff - battery_action
            else:
                grid_power = power_diff  # нестача покривається з мережі
        
        return grid_power, battery_action
