import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import numpy as np
import datetime

class EnergyForecaster:
    def __init__(self):
        self.models = {
            'solar_power': RandomForestRegressor(),
            'wind_power': RandomForestRegressor(),
            'consumption': RandomForestRegressor()
        }
        self.model_accuracy = {
            'solar_power': None,
            'wind_power': None,
            'consumption': None
        }

    def prepare_features(self, df):
        """Підготовка ознак для моделей прогнозування."""
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['day_of_year'] = df['timestamp'].dt.dayofyear
        return df

    def load_historical_data(self, file_path='data.csv'):
        """Завантажує історичні дані з CSV файлу."""
        try:
            df = pd.read_csv(file_path, parse_dates=['timestamp'])
            return df
        except FileNotFoundError:
            print(f"Помилка: Файл '{file_path}' не знайдено.")
            return None

    def train_models(self, historical_data):
        """Навчання моделей прогнозування."""
        if historical_data is None:
            return

        df = self.prepare_features(historical_data.copy()) # Використовуємо копію, щоб уникнути попередження SettingWithCopyWarning

        for target in ['solar_power', 'wind_power', 'consumption']:
            X = df[['hour', 'day_of_week', 'day_of_year']]
            y = df[target]

            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            self.models[target].fit(X_train, y_train)

            # Оцінка точності моделі (R-squared)
            score = self.models[target].score(X_test, y_test)
            self.model_accuracy[target] = score

    def predict(self, timestamp):
        """Прогнозування генерації та споживання для заданого часу."""
        features = pd.DataFrame({
            'hour': [timestamp.hour],
            'day_of_week': [timestamp.weekday()],
            'day_of_year': [timestamp.timetuple().tm_yday]
        })

        predictions = {
            'solar_power': max(0, self.models['solar_power'].predict(features)[0]),
            'wind_power': max(0, self.models['wind_power'].predict(features)[0]),
            'consumption': max(500, self.models['consumption'].predict(features)[0])
        }

        return predictions

    def predict_future(self, period='day', steps=24):
        """Прогнозування на майбутній період."""
        predictions = []
        now = datetime.datetime.now()
        if period == 'day':
            time_delta = datetime.timedelta(hours=1)
        elif period == 'week':
            time_delta = datetime.timedelta(hours=1) # Можна змінити на більший крок
            steps = 7 * 24
        elif period == 'month':
            time_delta = datetime.timedelta(hours=1) # Можна змінити на більший крок
            steps = 30 * 24
        else:
            return {"error": "Непідтримуваний період прогнозування"}

        for i in range(steps):
            future_timestamp = now + i * time_delta
            prediction = self.predict(future_timestamp)
            predictions.append({
                'timestamp': future_timestamp,
                **prediction
            })
        return pd.DataFrame(predictions)

    def get_model_accuracy(self):
        """Повертає точність моделей."""
        return {target: f"{accuracy*100:.2f}%" if accuracy is not None else "N/A"
                for target, accuracy in self.model_accuracy.items()}