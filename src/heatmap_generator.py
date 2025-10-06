#!/usr/bin/env python3
"""
UK Flood Risk Heat Map Generator
===============================

Generates comprehensive flood risk data for heat map visualization
using the trained ML model and UK data sources.

Author: UK Flood Mapping System
Date: 2024
"""

import sqlite3
import pandas as pd
import numpy as np
import json
from pathlib import Path
import pickle
from datetime import datetime, timedelta

class HeatMapGenerator:
    """Generate flood risk heat map data for visualization."""
    
    def __init__(self, db_path="flood_model.db", model_path="flood_model.pkl"):
        self.db_path = db_path
        self.model_path = model_path
        self.model = None
        self.scaler = None
        self.feature_names = None
        
    def load_model(self):
        """Load the trained flood risk model."""
        try:
            with open(self.model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.feature_names = model_data['feature_names']
            print(f"[OK] Model loaded successfully")
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
    
    def get_uk_regions_data(self):
        """Get comprehensive UK regions data with coordinates."""
        # Extended UK regions with coordinates and characteristics
        regions_data = [
            {
                "name": "Westminster",
                "lat": 51.4994,
                "lng": -0.1245,
                "population_density": 12000,
                "avg_elevation_m": 15,
                "area_km2": 21.5,
                "river_km_density": 0.8,
                "region_id": 1
            },
            {
                "name": "Camden",
                "lat": 51.5290,
                "lng": -0.1255,
                "population_density": 9800,
                "avg_elevation_m": 45,
                "area_km2": 21.8,
                "river_km_density": 0.6,
                "region_id": 2
            },
            {
                "name": "Islington",
                "lat": 51.5446,
                "lng": -0.1024,
                "population_density": 15000,
                "avg_elevation_m": 35,
                "area_km2": 14.9,
                "river_km_density": 0.4,
                "region_id": 3
            },
            {
                "name": "Hackney",
                "lat": 51.5456,
                "lng": -0.0550,
                "population_density": 13500,
                "avg_elevation_m": 25,
                "area_km2": 19.8,
                "river_km_density": 0.7,
                "region_id": 4
            },
            {
                "name": "Tower Hamlets",
                "lat": 51.5203,
                "lng": -0.0293,
                "population_density": 16000,
                "avg_elevation_m": 8,
                "area_km2": 19.8,
                "river_km_density": 1.2,
                "region_id": 5
            },
            {
                "name": "Richmond upon Thames",
                "lat": 51.4613,
                "lng": -0.3037,
                "population_density": 3200,
                "avg_elevation_m": 25,
                "area_km2": 57.4,
                "river_km_density": 0.9,
                "region_id": 6
            },
            {
                "name": "Kingston upon Thames",
                "lat": 51.4123,
                "lng": -0.3004,
                "population_density": 4500,
                "avg_elevation_m": 20,
                "area_km2": 37.3,
                "river_km_density": 1.1,
                "region_id": 7
            },
            {
                "name": "Wandsworth",
                "lat": 51.4567,
                "lng": -0.1920,
                "population_density": 8500,
                "avg_elevation_m": 18,
                "area_km2": 34.3,
                "river_km_density": 0.8,
                "region_id": 8
            },
            {
                "name": "Lambeth",
                "lat": 51.4963,
                "lng": -0.1117,
                "population_density": 11000,
                "avg_elevation_m": 12,
                "area_km2": 26.8,
                "river_km_density": 0.6,
                "region_id": 9
            },
            {
                "name": "Southwark",
                "lat": 51.5020,
                "lng": -0.0877,
                "population_density": 12000,
                "avg_elevation_m": 10,
                "area_km2": 28.9,
                "river_km_density": 0.7,
                "region_id": 10
            },
            {
                "name": "Greenwich",
                "lat": 51.4769,
                "lng": 0.0005,
                "population_density": 7500,
                "avg_elevation_m": 15,
                "area_km2": 47.3,
                "river_km_density": 0.9,
                "region_id": 11
            },
            {
                "name": "Lewisham",
                "lat": 51.4414,
                "lng": -0.0117,
                "population_density": 9000,
                "avg_elevation_m": 22,
                "area_km2": 35.2,
                "river_km_density": 0.5,
                "region_id": 12
            },
            {
                "name": "Bromley",
                "lat": 51.4038,
                "lng": 0.0148,
                "population_density": 2800,
                "avg_elevation_m": 35,
                "area_km2": 150.1,
                "river_km_density": 0.3,
                "region_id": 13
            },
            {
                "name": "Croydon",
                "lat": 51.3762,
                "lng": -0.0982,
                "population_density": 4200,
                "avg_elevation_m": 30,
                "area_km2": 86.5,
                "river_km_density": 0.4,
                "region_id": 14
            },
            {
                "name": "Sutton",
                "lat": 51.3614,
                "lng": -0.1937,
                "population_density": 3800,
                "avg_elevation_m": 28,
                "area_km2": 43.8,
                "river_km_density": 0.3,
                "region_id": 15
            }
        ]
        
        return regions_data
    
    def generate_weather_data(self, regions_data, days=30):
        """Generate realistic weather data for regions."""
        weather_data = []
        base_date = datetime.now() - timedelta(days=days)
        
        for region in regions_data:
            for day in range(days):
                date = base_date + timedelta(days=day)
                month = date.month
                
                # Generate realistic UK weather patterns
                base_rainfall = 2.0 + 3.0 * np.sin(2 * np.pi * month / 12)
                rainfall = max(0, np.random.normal(base_rainfall, 3.0))
                
                base_temp = 10.0 + 8.0 * np.sin(2 * np.pi * month / 12)
                temperature = np.random.normal(base_temp, 3.0)
                
                humidity = np.random.normal(75.0, 10.0)
                humidity = max(30, min(100, humidity))
                
                weather_data.append({
                    'region_id': region['region_id'],
                    'date': date.strftime('%Y-%m-%d'),
                    'rainfall_mm': round(rainfall, 1),
                    'temperature_c': round(temperature, 1),
                    'humidity_pct': round(humidity, 1)
                })
        
        return weather_data
    
    def generate_river_data(self, regions_data, days=30):
        """Generate river level and flow data."""
        river_data = []
        base_date = datetime.now() - timedelta(days=days)
        
        for region in regions_data:
            for day in range(days):
                date = base_date + timedelta(days=day)
                
                # Generate realistic river data
                base_level = 1.5 + np.random.normal(0, 0.3)
                level = max(0.1, base_level)
                
                base_flow = level * region['area_km2'] * 0.1
                flow = max(0.1, np.random.normal(base_flow, base_flow * 0.2))
                
                river_data.append({
                    'region_id': region['region_id'],
                    'date_time': date.strftime('%Y-%m-%d %H:%M:%S'),
                    'level_m': round(level, 2),
                    'flow_m3s': round(flow, 2),
                    'quality': 1
                })
        
        return river_data
    
    def calculate_risk_factors(self, region, weather_data, river_data):
        """Calculate individual risk factors for a region."""
        region_weather = [w for w in weather_data if w['region_id'] == region['region_id']]
        region_river = [r for r in river_data if r['region_id'] == region['region_id']]
        
        if not region_weather or not region_river:
            return {
                'rainfall_risk': 0.5,
                'elevation_risk': 0.5,
                'population_risk': 0.5,
                'river_risk': 0.5
            }
        
        # Rainfall risk (based on max rainfall)
        max_rainfall = max(w['rainfall_mm'] for w in region_weather)
        rainfall_risk = min(1.0, max_rainfall / 20.0)
        
        # Elevation risk (lower elevation = higher risk)
        elevation_risk = max(0, (50 - region['avg_elevation_m']) / 50.0)
        
        # Population risk (higher density = higher impact)
        population_risk = min(1.0, region['population_density'] / 20000.0)
        
        # River risk (based on flow and density)
        avg_flow = np.mean([r['flow_m3s'] for r in region_river])
        river_risk = min(1.0, (avg_flow * region['river_km_density']) / 10.0)
        
        return {
            'rainfall_risk': rainfall_risk,
            'elevation_risk': elevation_risk,
            'population_risk': population_risk,
            'river_risk': river_risk
        }
    
    def predict_flood_risk(self, region, weather_data, river_data):
        """Predict overall flood risk using the trained model."""
        if not self.model:
            # Fallback to simple calculation
            risk_factors = self.calculate_risk_factors(region, weather_data, river_data)
            return np.mean(list(risk_factors.values()))
        
        # Prepare features for ML model
        features = self.prepare_features_for_prediction(region, weather_data, river_data)
        
        if features is None:
            return 0.5
        
        # Make prediction
        try:
            if hasattr(self.model, 'predict_proba'):
                probability = self.model.predict_proba([features])[0][1]
                return probability
            else:
                prediction = self.model.predict([features])[0]
                return float(prediction)
        except Exception as e:
            print(f"Prediction error for {region['name']}: {e}")
            return 0.5
    
    def prepare_features_for_prediction(self, region, weather_data, river_data):
        """Prepare features for ML model prediction."""
        try:
            region_weather = [w for w in weather_data if w['region_id'] == region['region_id']]
            region_river = [r for r in river_data if r['region_id'] == region['region_id']]
            
            if not region_weather or not region_river:
                return None
            
            # Calculate features similar to the training data
            features = [
                np.mean([w['rainfall_mm'] for w in region_weather]),  # avg_rainfall_30d
                max([w['rainfall_mm'] for w in region_weather]),      # max_rainfall_30d
                sum([w['rainfall_mm'] for w in region_weather]),      # total_rainfall_30d
                np.mean([w['temperature_c'] for w in region_weather]), # avg_temp_30d
                np.mean([w['humidity_pct'] for w in region_weather]),  # avg_humidity_30d
                np.mean([r['flow_m3s'] for r in region_river]),        # avg_flow_30d
                max([r['flow_m3s'] for r in region_river]),            # max_flow_30d
                np.mean([r['level_m'] for r in region_river]),         # avg_level_30d
                max([r['level_m'] for r in region_river]),             # max_level_30d
                region['avg_elevation_m'],                              # avg_elevation_m
                region['population_density'],                           # population_density
                region['river_km_density'],                             # river_km_density
                np.mean([w['rainfall_mm'] for w in region_weather]) / max(region['avg_elevation_m'], 1), # rainfall_over_elev
                np.mean([r['flow_m3s'] for r in region_river]) / max(region['area_km2'], 1), # flow_per_area
                region['population_density'] * region['area_km2'],     # total_population
                0.0,  # avg_flood_severity (placeholder)
                0.0,  # avg_soil_permeability (placeholder)
                0.0   # avg_water_capacity (placeholder)
            ]
            
            return features
        except Exception as e:
            print(f"Feature preparation error: {e}")
            return None
    
    def generate_heatmap_data(self, output_file="heatmap_data.json"):
        """Generate comprehensive heat map data."""
        print("Generating UK flood risk heat map data...")
        
        # Load model if available
        self.load_model()
        
        # Get regions data
        regions_data = self.get_uk_regions_data()
        print(f"[OK] Loaded {len(regions_data)} UK regions")
        
        # Generate weather and river data
        weather_data = self.generate_weather_data(regions_data)
        river_data = self.generate_river_data(regions_data)
        print(f"[OK] Generated {len(weather_data)} weather records and {len(river_data)} river records")
        
        # Calculate risk for each region
        heatmap_data = []
        
        for region in regions_data:
            # Calculate individual risk factors
            risk_factors = self.calculate_risk_factors(region, weather_data, river_data)
            
            # Predict overall flood risk
            overall_risk = self.predict_flood_risk(region, weather_data, river_data)
            
            # Create heat map entry
            heatmap_entry = {
                "name": region["name"],
                "lat": region["lat"],
                "lng": region["lng"],
                "population_density": region["population_density"],
                "avg_elevation": region["avg_elevation_m"],
                "area_km2": region["area_km2"],
                "river_density": region["river_km_density"],
                "risk_factors": {
                    "overall": round(overall_risk, 3),
                    "rainfall": round(risk_factors["rainfall_risk"], 3),
                    "elevation": round(risk_factors["elevation_risk"], 3),
                    "population": round(risk_factors["population_risk"], 3),
                    "river": round(risk_factors["river_risk"], 3)
                },
                "risk_level": self.get_risk_level(overall_risk),
                "recommendations": self.get_recommendations(overall_risk)
            }
            
            heatmap_data.append(heatmap_entry)
        
        # Save to JSON file
        output_data = {
            "timestamp": datetime.now().isoformat(),
            "total_regions": len(heatmap_data),
            "data": heatmap_data,
            "statistics": self.calculate_statistics(heatmap_data)
        }
        
        with open(output_file, 'w') as f:
            json.dump(output_data, f, indent=2)
        
        print(f"[OK] Heat map data saved to {output_file}")
        print(f"[OK] Generated data for {len(heatmap_data)} regions")
        
        return output_data
    
    def get_risk_level(self, risk_value):
        """Get risk level description."""
        if risk_value < 0.3:
            return "Low Risk"
        elif risk_value < 0.7:
            return "Medium Risk"
        else:
            return "High Risk"
    
    def get_recommendations(self, risk_value):
        """Get recommendations based on risk level."""
        if risk_value < 0.3:
            return [
                "Continue regular monitoring",
                "Maintain existing flood defenses",
                "Review emergency plans annually"
            ]
        elif risk_value < 0.7:
            return [
                "Increase monitoring frequency",
                "Check flood defenses and drainage",
                "Prepare emergency supplies",
                "Monitor weather forecasts closely"
            ]
        else:
            return [
                "Activate emergency procedures",
                "Evacuate if necessary",
                "Contact emergency services",
                "Move valuables to higher ground"
            ]
    
    def calculate_statistics(self, heatmap_data):
        """Calculate overall statistics."""
        total = len(heatmap_data)
        high_risk = len([r for r in heatmap_data if r["risk_factors"]["overall"] >= 0.7])
        medium_risk = len([r for r in heatmap_data if 0.3 <= r["risk_factors"]["overall"] < 0.7])
        low_risk = len([r for r in heatmap_data if r["risk_factors"]["overall"] < 0.3])
        
        avg_risk = np.mean([r["risk_factors"]["overall"] for r in heatmap_data])
        
        return {
            "total_regions": total,
            "high_risk_regions": high_risk,
            "medium_risk_regions": medium_risk,
            "low_risk_regions": low_risk,
            "average_risk": round(avg_risk, 3),
            "high_risk_percentage": round((high_risk / total) * 100, 1)
        }


def main():
    """Main function to generate heat map data."""
    print("UK Flood Risk Heat Map Generator")
    print("=" * 40)
    
    generator = HeatMapGenerator()
    heatmap_data = generator.generate_heatmap_data()
    
    print("\nHeat Map Statistics:")
    stats = heatmap_data["statistics"]
    print(f"  Total Regions: {stats['total_regions']}")
    print(f"  High Risk: {stats['high_risk_regions']} ({stats['high_risk_percentage']}%)")
    print(f"  Medium Risk: {stats['medium_risk_regions']}")
    print(f"  Low Risk: {stats['low_risk_regions']}")
    print(f"  Average Risk: {stats['average_risk']}")
    
    print(f"\n[OK] Heat map data generation complete!")
    print(f"Open heatmap.html in your browser to view the interactive map")


if __name__ == "__main__":
    main()
