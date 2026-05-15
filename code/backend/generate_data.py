import pandas as pd
import datetime
import random
import numpy as np

def _generate_synthetic_weather(timestamp):
    """Генерує випадкові погодні умови для заданого часу."""
    hour = timestamp.hour
    month = timestamp.month

    # Загальна освітленість залежно від часу доби та пори року
    base_solar = max(0, 1000 * (1 - abs(hour - 12) / 12) * (1 - abs(month - 7) / 6))
    # Додаємо випадкові коливання
    solar_irradiance = max(0, base_solar + random.uniform(-200, 200))

    # Швидкість вітру залежно від часу та пори року
    base_wind = 5 + 3 * np.sin(2 * np.pi * hour / 24) + 2 * np.sin(2 * np.pi * month / 12)
    wind_speed = max(0, base_wind + random.uniform(-2, 2))

    return solar_irradiance, wind_speed

def generate_historical_data(days=30):
    """Генерує синтетичні історичні дані за вказану кількість днів."""
    start_date = datetime.datetime.now() - datetime.timedelta(days=days)
    timestamps = [start_date + datetime.timedelta(hours=i) for i in range(days * 24)]
    data = []
    for timestamp in timestamps:
        solar, wind = _generate_synthetic_weather(timestamp)
        hour = timestamp.hour
        day_of_week = timestamp.weekday()
        # Випадкове споживання з урахуванням часу доби та дня тижня
        base_consumption = 2000 + 1000 * np.sin(2 * np.pi * hour / 24)
        if day_of_week >= 5:  # Вихідні
            base_consumption *= 0.7
        consumption = max(1000, base_consumption + random.uniform(-500, 500))
        data.append({
            'timestamp': timestamp,
            'solar_power': max(0, solar * 5),  # Збільшено вихідну потужність сонячної енергії
            'wind_power': max(0, wind * wind * 10),  # Збільшено вихідну потужність вітрової енергії
            'consumption': consumption,
            'battery_level': random.uniform(20, 90) # Генеруємо більш реалістичні початкові рівні батареї
        })
    return pd.DataFrame(data)

def generate_data(days = 30):
    historical_df = generate_historical_data(days)
    historical_df.to_csv('data.csv', index=False)

if __name__ == "__main__":
    generate_data(days=30)
    print("Згенеровано та збережено 30 днів історичних даних у файл 'data.csv'.")