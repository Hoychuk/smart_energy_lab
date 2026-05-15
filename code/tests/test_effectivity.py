import pytest
import pandas as pd
from backend.effectivity import SystemEvaluator

class TestSystemEvaluator:
    """Тести для оцінки ефективності системи"""
    
    def test_initialization(self):
        """Тест ініціалізації SystemEvaluator"""
        evaluator = SystemEvaluator()
        
        assert 'renewable_usage' in evaluator.metrics
        assert 'grid_dependency' in evaluator.metrics
        assert 'battery_efficiency' in evaluator.metrics
    
    def test_calculate_metrics(self):
        """Тест розрахунку метрик"""
        evaluator = SystemEvaluator()
        
        history = [
            {'solar_power': 2000, 'wind_power': 1000, 'consumption': 3000, 'grid_power': 0, 'battery_action': 500},
            {'solar_power': 1500, 'wind_power': 800, 'consumption': 2500, 'grid_power': -200, 'battery_action': -300},
            {'solar_power': 3000, 'wind_power': 1500, 'consumption': 4000, 'grid_power': 500, 'battery_action': 0},
        ]
        
        metrics = evaluator.calculate_metrics(history)
        
        assert 'renewable_usage' in metrics
        assert 'grid_dependency' in metrics
        assert 'battery_efficiency' in metrics
        assert isinstance(metrics['renewable_usage'], float)
        assert isinstance(metrics['grid_dependency'], float)
        assert isinstance(metrics['battery_efficiency'], float)
    
    def test_calculate_metrics_renewable_usage(self):
        """Тест розрахунку використання ВДЕ"""
        evaluator = SystemEvaluator()
        
        # Випадок: 100% відновлюваної енергії
        history = [
            {'solar_power': 2500, 'wind_power': 1500, 'consumption': 4000, 'grid_power': 0, 'battery_action': 0}
        ]
        
        metrics = evaluator.calculate_metrics(history)
        assert metrics['renewable_usage'] == 1.0
    
    def test_calculate_metrics_grid_dependency(self):
        """Тест розрахунку залежності від мережі"""
        evaluator = SystemEvaluator()
        
        # Випадок: висока залежність від мережі
        history = [
            {'solar_power': 500, 'wind_power': 300, 'consumption': 3000, 'grid_power': -2200, 'battery_action': 0}
        ]
        
        metrics = evaluator.calculate_metrics(history)
        # grid_dependency = |grid_power| / consumption = 2200 / 3000 ≈ 0.733
        assert 0.73 <= metrics['grid_dependency'] <= 0.74
    
    def test_generate_report(self):
        """Тест генерації звіту"""
        evaluator = SystemEvaluator()
        
        history = [
            {'solar_power': 2000, 'wind_power': 1000, 'consumption': 3000, 'grid_power': 0, 'battery_action': 500},
            {'solar_power': 1500, 'wind_power': 800, 'consumption': 2500, 'grid_power': -200, 'battery_action': -300},
        ]
        
        report = evaluator.generate_report(history)
        
        assert 'performance_metrics' in report
        assert 'recommendations' in report
        assert isinstance(report['recommendations'], list)
    
    def test_generate_recommendations_low_renewable(self):
        """Тест рекомендацій при низькому використанні ВДЕ"""
        evaluator = SystemEvaluator()
        
        metrics = {
            'renewable_usage': 0.3,
            'grid_dependency': 0.2,
            'battery_efficiency': 0.9
        }
        
        recommendations = evaluator.generate_recommendations(metrics)
        
        assert any('збільшити потужність ВДЕ' in rec for rec in recommendations)
    
    def test_generate_recommendations_high_grid_dependency(self):
        """Тест рекомендацій при високій залежності від мережі"""
        evaluator = SystemEvaluator()
        
        metrics = {
            'renewable_usage': 0.7,
            'grid_dependency': 0.5,
            'battery_efficiency': 0.9
        }
        
        recommendations = evaluator.generate_recommendations(metrics)
        
        assert any('збільшення ємності акумулятора' in rec for rec in recommendations)
    
    def test_generate_recommendations_low_battery_efficiency(self):
        """Тест рекомендацій при низькій ефективності батареї"""
        evaluator = SystemEvaluator()
        
        metrics = {
            'renewable_usage': 0.7,
            'grid_dependency': 0.2,
            'battery_efficiency': 0.7
        }
        
        recommendations = evaluator.generate_recommendations(metrics)
        
        assert any('Ефективність акумулятора низька' in rec for rec in recommendations)
    
    def test_generate_recommendations_optimal(self):
        """Тест при оптимальній роботі системи"""
        evaluator = SystemEvaluator()
        
        metrics = {
            'renewable_usage': 0.8,
            'grid_dependency': 0.1,
            'battery_efficiency': 0.9
        }
        
        recommendations = evaluator.generate_recommendations(metrics)
        
        assert 'Система працює оптимально' in recommendations