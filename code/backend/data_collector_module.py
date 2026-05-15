import math
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
import time
import os

class DataCollector:
    def __init__(self, data_file='data.csv'):
        self.sensors = {
            'solar_power': {'min': 0, 'max': 5000},  # у ватах
            'wind_power': {'min': 0, 'max': 3000},
            'consumption': {'min': 1000, 'max': 6000},
            'battery_level': {'min': 0, 'max': 100}  # у відсотках
        }
        self.data_file = data_file
        self.last_update_time = None
        self._initialize_data_file()

    def _initialize_data_file(self):
        """Створює файл даних, якщо він не існує, із заголовками."""
        if not os.path.exists(self.data_file):
            df = pd.DataFrame(columns=['timestamp', 'solar_power', 'wind_power', 'consumption', 'battery_level'])
            df.to_csv(self.data_file, index=False)

    def _generate_sensor_data(self):
        """Генерація випадкових даних з урахуванням часу для імітації датчиків."""
        now = datetime.now()
        battery_level = random.uniform(20, 90)

        base_solar = max(0, 1000 * (1 - abs(now.hour - 12) / 12) * (1 - abs(now.month - 7) / 6))
        solar = max(0, base_solar + random.uniform(-200, 200))

        base_wind = 5 + 3 * np.sin(2 * np.pi * now.hour / 24) + 2 * np.sin(2 * np.pi * now.month / 12)
        wind = max(0, base_wind + random.uniform(-2, 2))

        base_consumption = 2000 + 1000 * np.sin(2 * np.pi * now.hour / 24)
        if now.weekday() >= 5:  # Вихідні
            base_consumption *= 0.7
        consumption = max(1000, base_consumption + random.uniform(-500, 500))
        return {
            'timestamp': now,
            'solar_power': max(0, solar * 5),
            'wind_power': max(0, wind * wind * 10),
            'consumption': consumption,
            'battery_level': battery_level
        }

    def read_sensor_data(self):
        """Імітація зчитування даних з IoT-датчиків."""
        return self._generate_sensor_data()

    def _append_to_data_file(self, data):
        """Додає нові дані до файлу data.csv."""
        df = pd.DataFrame([data])
        if os.path.exists(self.data_file):
            df.to_csv(self.data_file, mode='a', header=False, index=False)
        else:
            df.to_csv(self.data_file, index=False)

    def hourly_data_writer(self):
        """Записує згенеровані дані у файл data.csv кожну годину."""
        now = datetime.now()
        if self.last_update_time is None or (now - self.last_update_time) >= timedelta(hours=1):
            data = self._generate_sensor_data()
            self._append_to_data_file(data)
            self.last_update_time = now
            print(f"[{now.strftime('%Y-%m-%d %H:%M:%S')}] Дані записано у файл '{self.data_file}'.")
        else:
            print(f"[{now.strftime('%Y-%m-%d %H:%M:%S')}] Ще не час для запису даних.")

    '''def generate_historical_data(self, days=30):
        """Генерація історичних даних для аналізу та прогнозування."""
        now = datetime.now()
        data = []
        for i in range(days * 24):  # інтервали в годинах
            timestamp = now - timedelta(hours=i)
            solar = max(0, random.normalvariate(2500, 1000) *
                        (1 + 0.5 * math.sin(timestamp.hour / 24 * 2 * math.pi)))
            wind = max(0, random.normalvariate(1500, 500) *
                       (1 + 0.3 * math.cos(timestamp.hour / 24 * 2 * math.pi)))
            consumption = max(1000, random.normalvariate(3500, 1200) *
                              (1 + 0.7 * math.sin(timestamp.hour / 24 * 2 * math.pi)))
            battery_level = random.uniform(20, 90)
            data.append({
                'timestamp': timestamp,
                'solar_power': solar,
                'wind_power': wind,
                'consumption': consumption,
                'battery_level': battery_level
            })
        return pd.DataFrame(data)'''

if __name__ == '__main__':
    collector = DataCollector()
    print("Початкова генерація та ініціалізація файлу 'data.csv' з історичними даними за 1 день...")
    initial_data = collector.generate_historical_data(days=1)
    initial_data.to_csv(collector.data_file, index=False)
    collector.last_update_time = datetime.now() - timedelta(hours=2) # Щоб перше оновлення відбулося швидше

    try:
        while True:
            collector.hourly_data_writer()
            time.sleep(60 * 60)  # Засипання на 1 годину
    except KeyboardInterrupt:
        print("Процес погодинного запису даних завершено.")