from flask import Flask, render_template, jsonify, request
import threading
import time
from datetime import datetime, timedelta
import pandas as pd
import tkinter as tk

from backend.data_collector_module import DataCollector
from backend.energy_storage_managment import BatteryManager
from backend.forecasting_module import EnergyForecaster
from backend.monitoring import MonitoringVisualization
from backend.power_balancing_module import PowerBalancer
from backend.settings_manager import SettingsManager
from backend.generate_data import generate_data

app = Flask(__name__)

# Ініціалізація компонентів системи
data_collector = DataCollector()
forecaster = EnergyForecaster()
power_balancer = PowerBalancer()
battery_manager = BatteryManager()
monitoring = MonitoringVisualization()
settings_manager = SettingsManager()

# Завантаження та навчання моделей на історичних даних
generate_data(days=30)
historical_data = forecaster.load_historical_data()
forecaster.train_models(historical_data)

def run_tk():
    root = tk.Tk()
    # Ваш Tkinter код тут
    root.mainloop()

tk_thread = threading.Thread(target=run_tk, daemon=True)
tk_thread.start()

def system_operation_loop():
    """Основний цикл роботи системи"""
    while True:
        # Збір поточних даних
        current_data = data_collector.read_sensor_data()

        # Отримання прогнозу для поточного часу
        #forecast = forecaster.predict(current_data['timestamp'])

        # Балансування потужності
        grid_power, battery_action = power_balancer.balance_power(
            current_data,
            #forecast,
            0,
            battery_manager.current_level
        )

        # Оновлення рівня батареї 
        battery_level = battery_manager.update_battery_level(battery_action, 1/60)

        # Підготовка даних для моніторингу
        monitoring_data = {
            **current_data,
            'grid_power': grid_power,
            'battery_action': battery_action,
            'battery_level': battery_level / (battery_manager.capacity_kwh * 10)  # конвертуємо в відсотки
        }

        # Оновлення системи моніторингу
        monitoring.update_history(current_data['timestamp'], monitoring_data)

        # Засипання на 1 хвилину (симуляція)
        time.sleep(1)

# Запуск потоку системи
system_thread = threading.Thread(target=system_operation_loop, daemon=True)
system_thread.start()

@app.route('/')
def dashboard():
    """Основна сторінка інформаційної панелі"""
    try:
        dashboard_image = monitoring.generate_dashboard()
        if dashboard_image is None:
            return render_template('dashboard.html',
                               dashboard_image=None,
                               error="Дані ще не доступні")
        return render_template('dashboard.html',
                             dashboard_image=dashboard_image,
                             error=None)
    except Exception as e:
        return render_template('dashboard.html',
                             dashboard_image=None,
                             error=f"Помилка при генерації панелі: {str(e)}")

@app.route('/api/current_data')
def get_current_data():
    """API для отримання поточних даних системи"""
    if monitoring.history:
        return jsonify(monitoring.history[-1])
    return jsonify({})

@app.route('/api/history')
def api_history():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    period = request.args.get('period', 'all')

    historical_data_df = forecaster.load_historical_data()
    if historical_data_df is None:
        return jsonify({"error": "Не вдалося завантажити історичні дані"}), 500

    now = datetime.now()
    if period == '24h':
        cutoff = now - timedelta(hours=24)
        filtered_df = historical_data_df[historical_data_df['timestamp'] >= cutoff]
    elif period == '7d':
        cutoff = now - timedelta(days=7)
        filtered_df = historical_data_df[historical_data_df['timestamp'] >= cutoff]
    elif period == '30d':
        cutoff = now - timedelta(days=30)
        filtered_df = historical_data_df[historical_data_df['timestamp'] >= cutoff]
    else:
        filtered_df = historical_data_df

    # Сортування від нових до старих
    filtered_df = filtered_df.sort_values(by='timestamp', ascending=False)

    start = (page - 1) * per_page
    end = start + per_page
    history_slice = filtered_df.iloc[start:end].to_dict('records')
    total_records = len(filtered_df)

    # Конвертуємо datetime у строки для JSON
    formatted_history = []
    for record in history_slice:
        formatted_record = record.copy()
        formatted_record['timestamp'] = record['timestamp'].isoformat()
        formatted_history.append(formatted_record)

    return jsonify({
        'records': formatted_history,
        'total': total_records,
        'all_data': filtered_df.to_dict('records') # Відправляємо всі відфільтровані дані для клієнтської фільтрації
    })


# Додати нові маршрути після існуючих
@app.route('/analytics')
def analytics():
    """Сторінка аналітики"""
    accuracy = forecaster.get_model_accuracy()
    return render_template('analytics.html', accuracy=accuracy)

@app.route('/api/analytics')
def get_analytics():
    try:
        period = request.args.get('period', '24h')

        # Завантаження історичних даних
        historical_data = forecaster.load_historical_data()
        if historical_data is None:
            return jsonify({"error": "Не вдалося завантажити історичні дані"}), 500

        # Фільтрація історичних даних за періодом (для графіків споживання та генерації)
        now = datetime.now()
        if period == '24h':
            cutoff_history = now - timedelta(hours=24)
        elif period == '7d':
            cutoff_history = now - timedelta(days=7)
        elif period == '30d':
            cutoff_history = now - timedelta(days=30)
        else:
            cutoff_history = datetime.min  # Всі дані

        filtered_history = historical_data[historical_data['timestamp'] >= cutoff_history]

        if filtered_history.empty:
            return jsonify({"error": "Немає історичних даних за обраний період"}), 404

        hourly_history = filtered_history.set_index('timestamp').resample('h').mean().reset_index()
        daily_history = filtered_history.set_index('timestamp').resample('D').mean().reset_index()

        # Отримання прогнозованих даних
        if period == '24h':
            forecast_df = forecaster.predict_future(period='day', steps=24)
        elif period == '7d':
            forecast_df = forecaster.predict_future(period='week', steps=7*24)
        elif period == '30d':
            forecast_df = forecaster.predict_future(period='month', steps=30*24)
        else:
            forecast_df = forecaster.predict_future(period='day', steps=24) # За замовчуванням прогноз на день

        return jsonify({
            "hourly_history": hourly_history.to_dict('records'),
            "daily_history": daily_history.to_dict('records'),
            "hourly_forecast": forecast_df.to_dict('records'),
            "stats": {
                "total_produced": hourly_history['solar_power'].sum() + hourly_history['wind_power'].sum() if not hourly_history.empty else 0,
                "total_consumed": hourly_history['consumption'].sum() if not hourly_history.empty else 0,
                "efficiency": ((hourly_history['solar_power'].sum() + hourly_history['wind_power'].sum()) / hourly_history['consumption'].sum() * 100) if not hourly_history.empty and hourly_history['consumption'].sum() > 0 else 0,
                "max_solar": hourly_history['solar_power'].max() if not hourly_history.empty else 0,
                "max_wind": hourly_history['wind_power'].max() if not hourly_history.empty else 0,
                "min_battery": filtered_history['battery_level'].min() * 100 if not filtered_history.empty and 'battery_level' in filtered_history.columns else 0
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/forecast', methods=['GET'])
def get_forecast():
    period = request.args.get('period', 'day')
    forecast_data = forecaster.predict_future(period=period)
    return jsonify(forecast_data.to_dict('records'))

@app.route('/api/accuracy')
def get_accuracy():
    return jsonify(forecaster.get_model_accuracy())

@app.route('/settings')
def settings():
    """Сторінка налаштувань"""
    return render_template('settings.html')

@app.route('/history')
def history():
    """Сторінка історичних даних"""
    return render_template('history.html', history_data=monitoring.history)

@app.route('/current')
def current():
    """Сторінка поточних даних"""
    current_data = monitoring.history[-1] if monitoring.history else {}
    return render_template('current.html', current_data=current_data)

@app.route('/api/settings', methods=['GET'])
def get_settings():
    """Отримання всіх налаштувань системи"""
    settings = settings_manager.load_settings()
    # Додаємо нові налаштування, якщо їх немає
    new_settings_defaults = {
        'min_battery_level': 20,
        'max_battery_level': 95,
        'priority': 'renewable_first',
        'predictive_balancing': False,
        'alert_email': '',
        'emergency_mode': False,
        'auto_report': False,
        'electricity_tariff': 4.5,
        'sell_tariff': 3.2,
        'peak_discharge': 'enabled',
        'peak_hours': '17:00-21:00'
    }
    
    # Додаємо відсутні ключі
    for key, default_value in new_settings_defaults.items():
        if key not in settings:
            settings[key] = default_value
    
    return jsonify(settings)

@app.route('/api/settings', methods=['POST'])
def save_settings():
    """Збереження всіх налаштувань системи"""
    try:
        new_settings = request.get_json()
        current_settings = settings_manager.load_settings()
        
        # Оновлюємо всі налаштування
        current_settings.update(new_settings)
        
        # Оновлюємо налаштування в PowerBalancer
        power_balancer.update_settings(
            battery_capacity=current_settings.get('battery_capacity', 10),
            max_charge_rate=current_settings.get('max_charge_rate', 5),
            max_discharge_rate=current_settings.get('max_discharge_rate', 5)
        )
        
        # Оновлюємо налаштування в BatteryManager
        battery_manager.capacity_kwh = current_settings.get('battery_capacity', 10)
        
        settings_manager.save_settings(current_settings)
        return jsonify({"status": "success", "message": "Settings saved successfully"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)