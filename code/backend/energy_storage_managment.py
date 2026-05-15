class BatteryManager:
    def __init__(self, capacity_kwh=10):
        self.capacity_kwh = capacity_kwh
        self.current_level = capacity_kwh * 1000 * 0.5  # Початковий рівень 50% у ват-годинах

    def update_battery_level(self, battery_action, time_elapsed_hours):
        """
        Оновлення рівня заряду батареї на основі дії та часу
        battery_action: позитивне значення — заряджання, негативне — розряджання (у ватах)
        time_elapsed_hours: час, що минув з моменту останнього оновлення (у годинах)
        """
        energy_change_wh = battery_action * time_elapsed_hours

        if battery_action > 0:  # Заряджання
            self.current_level = min(
                self.capacity_kwh * 1000,
                self.current_level + energy_change_wh * 0.95  # ККД заряджання — 95%
            )
        elif battery_action < 0:  # Розряджання
            self.current_level = max(
                0,
                self.current_level + energy_change_wh / 0.95  # ККД розряджання — 95%
            )

        return self.current_level
