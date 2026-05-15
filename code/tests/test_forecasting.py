import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from backend.forecasting_module import EnergyForecaster

class TestEnergyForecaster:
    """Тести для модуля прогнозування"""
    
    def test_initialization(self):
        """Тест ініціалізації EnergyForecaster"""
        forecaster = EnergyForecaster()
        
        assert 'solar_power' in forecaster.models
        assert 'wind_power' in forecaster.models
        assert 'consumption' in forecaster.models
        assert forecaster.model_accuracy is not None
    
    def test_prepare_features(self, sample_historical_data):
        """Тест підготовки ознак"""
        forecaster = EnergyForecaster()
        df_with_features = forecaster.prepare_features(sample_historical_data.copy())
        
        assert 'hour' in df_with_features.columns
        assert 'day_of_week' in df_with_features.columns
        assert 'day_of_year' in df_with_features.columns
        
        # Перевірка значень
        assert df_with_features['hour'].min() >= 0
        assert df_with_features['hour'].max() <= 23
        assert df_with_features['day_of_week'].min() >= 0
        assert df_with_features['day_of_week'].max() <= 6
    
    def test_load_historical_data(self, temp_csv_file, sample_historical_data):
        """Тест завантаження історичних даних"""
        sample_historical_data.to_csv(temp_csv_file, index=False)
        
        forecaster = EnergyForecaster()
        df = forecaster.load_historical_data(temp_csv_file)
        
        assert df is not None
        assert len(df) == len(sample_historical_data)
    
    def test_load_historical_data_file_not_found(self):
        """Тест при відсутності файлу"""
        forecaster = EnergyForecaster()
        df = forecaster.load_historical_data('non_existent_file.csv')
        
        assert df is None
    
    def test_train_models(self, sample_historical_data):
        """Тест навчання моделей"""
        forecaster = EnergyForecaster()
        forecaster.train_models(sample_historical_data)
        
        # Перевірка, що моделі навчені
        for model in forecaster.models.values():
            assert hasattr(model, 'estimators_')  # RandomForest має цей атрибут після навчання
    
    def test_predict(self, sample_historical_data):
        """Тест прогнозування для конкретного часу"""
        forecaster = EnergyForecaster()
        forecaster.train_models(sample_historical_data)
        
        timestamp = datetime(2024, 1, 15, 12, 0, 0)
        predictions = forecaster.predict(timestamp)
        
        assert 'solar_power' in predictions
        assert 'wind_power' in predictions
        assert 'consumption' in predictions
        
        # Прогнозовані значення мають бути невід'ємними
        assert predictions['solar_power'] >= 0
        assert predictions['wind_power'] >= 0
        assert predictions['consumption'] >= 500
    
    def test_predict_future_day(self, sample_historical_data):
        """Тест прогнозування на день вперед"""
        forecaster = EnergyForecaster()
        forecaster.train_models(sample_historical_data)
        
        predictions = forecaster.predict_future(period='day', steps=24)
        
        assert len(predictions) == 24
        assert 'timestamp' in predictions.columns
        assert 'solar_power' in predictions.columns
        assert 'wind_power' in predictions.columns
        assert 'consumption' in predictions.columns
    
    def test_predict_future_week(self, sample_historical_data):
        """Тест прогнозування на тиждень вперед"""
        forecaster = EnergyForecaster()
        forecaster.train_models(sample_historical_data)
        
        predictions = forecaster.predict_future(period='week')
        
        assert len(predictions) == 7 * 24
    
    def test_get_model_accuracy(self, sample_historical_data):
        """Тест отримання точності моделей"""
        forecaster = EnergyForecaster()
        forecaster.train_models(sample_historical_data)
        
        accuracy = forecaster.get_model_accuracy()
        
        assert 'solar_power' in accuracy
        assert 'wind_power' in accuracy
        assert 'consumption' in accuracy
        
        # Точність має бути числом або 'N/A'
        for target in ['solar_power', 'wind_power', 'consumption']:
            acc = accuracy[target]
            assert acc == 'N/A' or (isinstance(acc, str) and acc.endswith('%'))
    
    def test_prediction_consistency(self, sample_historical_data):
        """Тест узгодженості прогнозів для однакових часів"""
        forecaster = EnergyForecaster()
        forecaster.train_models(sample_historical_data)
        
        timestamp1 = datetime(2024, 1, 15, 10, 0, 0)
        timestamp2 = datetime(2024, 1, 15, 10, 0, 0)
        
        pred1 = forecaster.predict(timestamp1)
        pred2 = forecaster.predict(timestamp2)
        
        # Однакові вхідні дані мають давати однакові прогнози
        assert pred1['solar_power'] == pred2['solar_power']
        assert pred1['wind_power'] == pred2['wind_power']
        assert pred1['consumption'] == pred2['consumption']