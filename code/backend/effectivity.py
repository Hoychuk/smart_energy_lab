import pandas as pd


class SystemEvaluator:
    def __init__(self):
        self.metrics = {
            'renewable_usage': [],
            'grid_dependency': [],
            'battery_efficiency': []
        }
    
    def calculate_metrics(self, history):
        """Calculate performance metrics"""
        df = pd.DataFrame(history)
        
        # Renewable energy usage
        total_renewable = df['solar_power'] + df['wind_power']
        renewable_usage = (total_renewable / df['consumption']).mean()
        
        # Grid dependency (absolute value to consider both import and export)
        grid_dependency = (df['grid_power'].abs() / df['consumption']).mean()
        
        # Battery efficiency (considering charge/discharge cycles)
        charge_energy = df[df['battery_action'] > 0]['battery_action'].sum() / 60  # convert to Wh
        discharge_energy = df[df['battery_action'] < 0]['battery_action'].abs().sum() / 60
        battery_efficiency = discharge_energy / charge_energy if charge_energy > 0 else 0
        
        return {
            'renewable_usage': renewable_usage,
            'grid_dependency': grid_dependency,
            'battery_efficiency': battery_efficiency
        }
    
    def generate_report(self, history):
        """Generate performance evaluation report"""
        metrics = self.calculate_metrics(history)
        
        report = {
            'performance_metrics': metrics,
            'recommendations': self.generate_recommendations(metrics)
        }
        
        return report
    
    def generate_recommendations(self, metrics):
        """Generate recommendations based on metrics"""
        recommendations = []
        
        if metrics['renewable_usage'] < 0.5:
            recommendations.append("Рекомендується збільшити потужність ВДЕ або оптимізувати їх використання")
        
        if metrics['grid_dependency'] > 0.3:
            recommendations.append("Високе навантаження на мережу. Розгляньте збільшення ємності акумулятора")
        
        if metrics['battery_efficiency'] < 0.85:
            recommendations.append("Ефективність акумулятора низька. Перевірте стан батареї та алгоритм управління")
        
        return recommendations if recommendations else ["Система працює оптимально"]