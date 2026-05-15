import pytest
import pandas as pd
import tempfile
import os
from datetime import datetime, timedelta

@pytest.fixture
def temp_csv_file():
    """Створює тимчасовий CSV файл для тестів"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        temp_path = f.name
    
    yield temp_path
    
    if os.path.exists(temp_path):
        os.unlink(temp_path)

@pytest.fixture
def sample_historical_data():
    """Створює зразок історичних даних для тестування"""
    data = []
    start_date = datetime(2024, 1, 1, 0, 0, 0)
    
    for i in range(100):
        timestamp = start_date + timedelta(hours=i)
        data.append({
            'timestamp': timestamp,
            'solar_power': 1000 + i * 10,
            'wind_power': 500 + i * 5,
            'consumption': 2000 + i * 8,
            'battery_level': 50 + (i % 50)
        })
    
    return pd.DataFrame(data)

@pytest.fixture
def sample_current_data():
    """Створює зразок поточних даних"""
    return {
        'timestamp': datetime.now(),
        'solar_power': 2500,
        'wind_power': 1200,
        'consumption': 3000,
        'battery_level': 75
    }