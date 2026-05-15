import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from io import BytesIO
import base64

import pandas as pd

class MonitoringVisualization:
    def __init__(self):
        self.history = []
    
    def update_history(self, timestamp, data):
        """Оновити історію системи новими даними"""
        record = {
            'timestamp': timestamp,
            'solar_power': data['solar_power'],
            'wind_power': data['wind_power'],
            'consumption': data['consumption'],
            'battery_level': data['battery_level'],
            'grid_power': data.get('grid_power', 0),
            'battery_action': data.get('battery_action', 0)
        }
        self.history.append(record)
    
    '''def generate_dashboard(self, hours=24):
        """Генерація візуалізації для останніх вказаних годин"""
        if not self.history:
            return None  # Немає даних для відображення
        
        df = pd.DataFrame(self.history[-hours*60:])  # припускаємо, що дані зібрані щохвилини
        
        plt.figure(figsize=(15, 10))
        
        # Генерація та споживання енергії
        plt.subplot(3, 1, 1)
        plt.plot(df['timestamp'], df['solar_power'], label='Сонячна енергія')
        plt.plot(df['timestamp'], df['wind_power'], label='Вітрова енергія')
        plt.plot(df['timestamp'], df['consumption'], label='Споживання')
        plt.title('Генерація та споживання енергії')
        plt.ylabel('Потужність (Вт)')
        plt.legend()
        plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
        
        # Енергія з мережі та дія батареї
        plt.subplot(3, 1, 2)
        plt.plot(df['timestamp'], df['grid_power'], label='Енергія з мережі')
        plt.plot(df['timestamp'], df['battery_action'], label='Дія батареї')
        plt.title('Взаємодія з мережею та активність батареї')
        plt.ylabel('Потужність (Вт)')
        plt.legend()
        plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
        
        # Рівень заряду батареї
        plt.subplot(3, 1, 3)
        plt.plot(df['timestamp'], df['battery_level'], label='Рівень заряду батареї')
        plt.title('Стан заряду батареї')
        plt.ylabel('Заряд (%)')
        plt.xlabel('Час')
        plt.legend()
        plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
        
        plt.tight_layout()
        
        # Зберегти графік у байтовий потік для відображення на веб-інтерфейсі
        buf = BytesIO()
        plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        image_base64 = base64.b64encode(buf.read()).decode('utf-8')
        plt.close()
        
        return image_base64'''
