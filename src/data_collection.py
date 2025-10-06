#!/usr/bin/env python3
"""
UK Data Collection Scripts
==========================

Scripts to collect data from UK data sources:
- Environment Agency Flood Monitoring API
- NRFA (National River Flow Archive)
- Met Office HadUK-Grid (manual download required)
- ONS Open Geography Portal

All data uses UK metric units (mm, m, m³/s, people/km²)
"""

import requests
import pandas as pd
import numpy as np
from pathlib import Path
import time
import json
from datetime import datetime, timedelta
import sqlite3

# Configuration
DATA_FOLDER = Path("data")
DATA_FOLDER.mkdir(exist_ok=True)

# API endpoints
EA_FLOOD_API = "https://environment.data.gov.uk/flood-monitoring"
EA_HYDROLOGY_API = "https://environment.data.gov.uk/hydrology"

class UKDataCollector:
    """Collect data from UK data sources for flood risk modeling."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'UK-Flood-Mapping/1.0 (Educational Research)'
        })
        
    def collect_ea_stations(self, limit=100):
        """Collect Environment Agency monitoring stations."""
        print("Collecting EA monitoring stations...")
        
        url = f"{EA_FLOOD_API}/id/stations"
        params = {'_limit': limit}
        
        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            stations = []
            for item in data.get('items', []):
                station = {
                    'station_id': item.get('@id', '').split('/')[-1],
                    'station_name': item.get('label', ''),
                    'river_name': item.get('riverName', ''),
                    'lat': item.get('lat', None),
                    'lon': item.get('long', None),
                    'catchment_area_km2': item.get('catchmentArea', None),
                    'station_reference': item.get('stationReference', ''),
                    'url': item.get('@id', '')
                }
                stations.append(station)
                
            df = pd.DataFrame(stations)
            df.to_csv(DATA_FOLDER / "ea_stations.csv", index=False)
            print(f"[OK] Collected {len(df)} EA stations")
            return df
            
        except Exception as e:
            print(f"Error collecting EA stations: {e}")
            return pd.DataFrame()
            
    def collect_ea_measurements(self, station_ids=None, days_back=30):
        """Collect river level and flow measurements from EA stations."""
        if station_ids is None:
            # Use some example station IDs
            station_ids = ["34006", "34007", "34008", "34009", "34010"]
            
        print(f"Collecting EA measurements for {len(station_ids)} stations...")
        
        all_measurements = []
        start_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        
        for i, station_id in enumerate(station_ids):
            print(f"  Station {i+1}/{len(station_ids)}: {station_id}")
            
            try:
                # Get measurements for this station
                url = f"{EA_FLOOD_API}/id/stations/{station_id}/readings"
                params = {
                    'since': start_date,
                    '_limit': 1000
                }
                
                response = self.session.get(url, params=params, timeout=30)
                response.raise_for_status()
                data = response.json()
                
                for item in data.get('items', []):
                    measurement = {
                        'station_id': station_id,
                        'date_time': item.get('dateTime', ''),
                        'value': item.get('value', None),
                        'parameter': item.get('parameter', ''),
                        'unit': item.get('unit', ''),
                        'qualifier': item.get('qualifier', '')
                    }
                    all_measurements.append(measurement)
                    
                time.sleep(0.1)  # Be respectful to the API
                
            except Exception as e:
                print(f"    Error collecting data for station {station_id}: {e}")
                continue
                
        df = pd.DataFrame(all_measurements)
        
        if len(df) > 0:
            # Separate level and flow measurements
            levels = df[df['parameter'] == 'level'].copy()
            flows = df[df['parameter'] == 'flow'].copy()
            
            # Clean and format data
            if len(levels) > 0:
                levels['level_m'] = pd.to_numeric(levels['value'], errors='coerce')
                levels = levels[['station_id', 'date_time', 'level_m']].dropna()
                levels.to_csv(DATA_FOLDER / "ea_river_levels.csv", index=False)
                print(f"[OK] Collected {len(levels)} level measurements")
                
            if len(flows) > 0:
                flows['flow_m3s'] = pd.to_numeric(flows['value'], errors='coerce')
                flows = flows[['station_id', 'date_time', 'flow_m3s']].dropna()
                flows.to_csv(DATA_FOLDER / "ea_river_flows.csv", index=False)
                print(f"[OK] Collected {len(flows)} flow measurements")
                
        return df
        
    def collect_nrfa_data(self, station_ids=None):
        """Collect data from NRFA (National River Flow Archive)."""
        if station_ids is None:
            # Example NRFA station IDs
            station_ids = ["39001", "39002", "39003"]
            
        print(f"Collecting NRFA data for {len(station_ids)} stations...")
        
        all_data = []
        
        for station_id in station_ids:
            try:
                # NRFA API endpoint (this is a simplified example)
                url = f"https://nrfa.ceh.ac.uk/data/station/flow/{station_id}"
                
                # Note: NRFA may require different authentication or endpoints
                # This is a placeholder for the actual implementation
                print(f"  NRFA station {station_id} - API endpoint needs verification")
                
            except Exception as e:
                print(f"    Error with NRFA station {station_id}: {e}")
                continue
                
        return pd.DataFrame(all_data)
        
    def create_sample_regions(self):
        """Create sample UK regions data (LADs)."""
        print("Creating sample regions data...")
        
        # Sample UK Local Authority Districts with realistic data
        regions = [
            {
                'region_id': 1,
                'region_name': 'Westminster',
                'population_density': 12000.0,  # people/km²
                'avg_elevation_m': 15.0,        # metres
                'area_km2': 21.5,
                'lat_centroid': 51.4994,
                'lon_centroid': -0.1245,
                'river_km_density': 0.8
            },
            {
                'region_id': 2,
                'region_name': 'Camden',
                'population_density': 9800.0,
                'avg_elevation_m': 45.0,
                'area_km2': 21.8,
                'lat_centroid': 51.5290,
                'lon_centroid': -0.1255,
                'river_km_density': 0.6
            },
            {
                'region_id': 3,
                'region_name': 'Islington',
                'population_density': 15000.0,
                'avg_elevation_m': 35.0,
                'area_km2': 14.9,
                'lat_centroid': 51.5446,
                'lon_centroid': -0.1024,
                'river_km_density': 0.4
            },
            {
                'region_id': 4,
                'region_name': 'Hackney',
                'population_density': 13500.0,
                'avg_elevation_m': 25.0,
                'area_km2': 19.8,
                'lat_centroid': 51.5456,
                'lon_centroid': -0.0550,
                'river_km_density': 0.7
            },
            {
                'region_id': 5,
                'region_name': 'Tower Hamlets',
                'population_density': 16000.0,
                'avg_elevation_m': 8.0,
                'area_km2': 19.8,
                'lat_centroid': 51.5203,
                'lon_centroid': -0.0293,
                'river_km_density': 1.2
            }
        ]
        
        df = pd.DataFrame(regions)
        df.to_csv(DATA_FOLDER / "regions.csv", index=False)
        print(f"[OK] Created {len(df)} sample regions")
        return df
        
    def create_sample_weather(self, regions_df, days=30):
        """Create sample weather data for regions."""
        print(f"Creating sample weather data for {days} days...")
        
        weather_data = []
        base_date = datetime.now() - timedelta(days=days)
        
        for region in regions_df.itertuples():
            for day in range(days):
                date = base_date + timedelta(days=day)
                
                # Generate realistic UK weather patterns
                # Higher rainfall in winter months, temperature variation
                month = date.month
                
                # Base rainfall (mm/day) - higher in winter
                base_rainfall = 2.0 + 3.0 * np.sin(2 * np.pi * month / 12)
                rainfall = max(0, np.random.normal(base_rainfall, 3.0))
                
                # Temperature (°C) - seasonal variation
                base_temp = 10.0 + 8.0 * np.sin(2 * np.pi * month / 12)
                temperature = np.random.normal(base_temp, 3.0)
                
                # Humidity (%)
                humidity = np.random.normal(75.0, 10.0)
                humidity = max(30, min(100, humidity))
                
                weather_data.append({
                    'region_id': region.region_id,
                    'date': date.strftime('%Y-%m-%d'),
                    'rainfall_mm': round(rainfall, 1),
                    'temperature_c': round(temperature, 1),
                    'humidity_pct': round(humidity, 1)
                })
                
        df = pd.DataFrame(weather_data)
        df.to_csv(DATA_FOLDER / "weather.csv", index=False)
        print(f"[OK] Created {len(df)} weather records")
        return df
        
    def create_sample_river_data(self, regions_df, days=30):
        """Create sample river station and level data."""
        print("Creating sample river data...")
        
        # River stations
        stations = []
        for i, region in enumerate(regions_df.itertuples()):
            station = {
                'station_id': f"EA{i+1:03d}",
                'station_name': f"River Station {i+1}",
                'region_id': region.region_id,
                'river_name': f"River {chr(65+i)}",  # River A, B, C, etc.
                'lat': region.lat_centroid + np.random.normal(0, 0.01),
                'lon': region.lon_centroid + np.random.normal(0, 0.01),
                'catchment_area_km2': region.area_km2 * np.random.uniform(0.5, 2.0)
            }
            stations.append(station)
            
        stations_df = pd.DataFrame(stations)
        stations_df.to_csv(DATA_FOLDER / "river_stations.csv", index=False)
        print(f"[OK] Created {len(stations_df)} river stations")
        
        # River levels and flows
        levels_data = []
        flows_data = []
        base_date = datetime.now() - timedelta(days=days)
        
        for station in stations:
            for day in range(days):
                date = base_date + timedelta(days=day)
                
                # Generate realistic river data
                # Base level (m) - varies with rainfall
                base_level = 1.5 + np.random.normal(0, 0.3)
                level = max(0.1, base_level)
                
                # Flow (m³/s) - related to level and catchment area
                base_flow = level * station['catchment_area_km2'] * 0.1
                flow = max(0.1, np.random.normal(base_flow, base_flow * 0.2))
                
                levels_data.append({
                    'station_id': station['station_id'],
                    'date_time': date.strftime('%Y-%m-%d %H:%M:%S'),
                    'level_m': round(level, 2),
                    'flow_m3s': round(flow, 2),
                    'quality': 1
                })
                
        levels_df = pd.DataFrame(levels_data)
        levels_df.to_csv(DATA_FOLDER / "river_levels.csv", index=False)
        print(f"[OK] Created {len(levels_df)} river level records")
        
        return stations_df, levels_df
        
    def create_sample_flood_events(self, regions_df, years=3):
        """Create sample historical flood events."""
        print(f"Creating sample flood events for {years} years...")
        
        events = []
        base_date = datetime.now() - timedelta(days=years * 365)
        
        for region in regions_df.itertuples():
            # Generate 0-3 flood events per region per year
            for year in range(years):
                year_start = base_date + timedelta(days=year * 365)
                
                # Random number of flood events (0-3)
                num_events = np.random.poisson(1.5)
                
                for _ in range(num_events):
                    # Random date within the year
                    day_offset = np.random.randint(0, 365)
                    event_date = year_start + timedelta(days=day_offset)
                    
                    # Skip if date is in the future
                    if event_date > datetime.now():
                        continue
                        
                    event = {
                        'region_id': region.region_id,
                        'date': event_date.strftime('%Y-%m-%d'),
                        'flood_occurred': 1,
                        'severity': np.random.uniform(0.3, 1.0),
                        'source': 'Sample Data',
                        'notes': f'Simulated flood event in {region.region_name}'
                    }
                    events.append(event)
                    
        df = pd.DataFrame(events)
        df.to_csv(DATA_FOLDER / "flood_events.csv", index=False)
        print(f"[OK] Created {len(df)} flood events")
        return df
        
    def create_sample_soil_data(self, regions_df):
        """Create sample soil data for regions."""
        print("Creating sample soil data...")
        
        soil_data = []
        soil_types = ['Clay', 'Sandy', 'Loamy', 'Peaty', 'Chalky']
        
        for region in regions_df.itertuples():
            soil_type = np.random.choice(soil_types)
            
            # Soil properties based on type
            if soil_type == 'Clay':
                permeability = np.random.uniform(0.1, 2.0)  # mm/hour
                water_capacity = np.random.uniform(200, 400)  # mm
            elif soil_type == 'Sandy':
                permeability = np.random.uniform(10, 50)
                water_capacity = np.random.uniform(50, 150)
            elif soil_type == 'Loamy':
                permeability = np.random.uniform(2, 10)
                water_capacity = np.random.uniform(150, 300)
            elif soil_type == 'Peaty':
                permeability = np.random.uniform(0.5, 5)
                water_capacity = np.random.uniform(300, 500)
            else:  # Chalky
                permeability = np.random.uniform(5, 20)
                water_capacity = np.random.uniform(100, 250)
                
            soil_data.append({
                'region_id': region.region_id,
                'soil_type': soil_type,
                'permeability_mmh': round(permeability, 1),
                'water_capacity_mm': round(water_capacity, 1)
            })
            
        df = pd.DataFrame(soil_data)
        df.to_csv(DATA_FOLDER / "soil_data.csv", index=False)
        print(f"[OK] Created {len(df)} soil records")
        return df
        
    def collect_all_sample_data(self):
        """Collect all sample data for testing the model."""
        print("Creating complete sample dataset...")
        
        # Create regions first
        regions_df = self.create_sample_regions()
        
        # Create dependent data
        weather_df = self.create_sample_weather(regions_df)
        stations_df, levels_df = self.create_sample_river_data(regions_df)
        events_df = self.create_sample_flood_events(regions_df)
        soil_df = self.create_sample_soil_data(regions_df)
        
        print(f"\n[OK] Sample dataset complete!")
        print(f"  Regions: {len(regions_df)}")
        print(f"  Weather records: {len(weather_df)}")
        print(f"  River stations: {len(stations_df)}")
        print(f"  River levels: {len(levels_df)}")
        print(f"  Flood events: {len(events_df)}")
        print(f"  Soil records: {len(soil_df)}")
        
        return {
            'regions': regions_df,
            'weather': weather_df,
            'river_stations': stations_df,
            'river_levels': levels_df,
            'flood_events': events_df,
            'soil_data': soil_df
        }


def main():
    """Main function to collect data."""
    print("UK Data Collection for Flood Risk Modeling")
    print("=" * 50)
    
    collector = UKDataCollector()
    
    # Option 1: Collect real data from APIs (limited by API access)
    print("\n1. Collecting real data from APIs...")
    try:
        ea_stations = collector.collect_ea_stations(limit=50)
        if len(ea_stations) > 0:
            station_ids = ea_stations['station_id'].head(5).tolist()
            collector.collect_ea_measurements(station_ids, days_back=7)
    except Exception as e:
        print(f"API collection failed: {e}")
        print("Continuing with sample data...")
    
    # Option 2: Create sample data for testing
    print("\n2. Creating sample data...")
    sample_data = collector.collect_all_sample_data()
    
    print("\n[OK] Data collection complete!")
    print(f"Check the {DATA_FOLDER}/ folder for CSV files")


if __name__ == "__main__":
    main()
