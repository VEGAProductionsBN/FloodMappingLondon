# UK Flood Risk Prediction Model

A comprehensive machine learning system for predicting flood risk in UK regions using official UK data sources and metric units (mm, m, m³/s, people/km²).

## Overview

This system combines multiple UK data sources to create a robust flood risk prediction model:

- **Weather Data**: HadUK-Grid rainfall and temperature (Met Office)
- **River Data**: Environment Agency river levels and flows
- **Population**: ONS population density data
- **Historical Events**: Environment Agency flood records
- **Soil Data**: UK soil characteristics and permeability

## Data Sources

### Primary UK Data Sources

1. **HadUK-Grid (Met Office)**
   - Daily rainfall (mm) and temperature (°C) data
   - Gridded data covering the UK
   - [Download from Met Office](https://www.metoffice.gov.uk/research/climate/maps-and-data/data/haduk-grid)

2. **Environment Agency Flood Monitoring API**
   - Real-time river levels (m) and flows (m³/s)
   - Station metadata and catchment areas
   - [API Documentation](https://environment.data.gov.uk/flood-monitoring/doc/reference)

3. **NRFA (National River Flow Archive)**
   - Historical river flow data (m³/s)
   - Station information and catchment characteristics
   - [NRFA Website](https://nrfa.ceh.ac.uk/)

4. **ONS Open Geography Portal**
   - UK Local Authority District boundaries
   - Population density (people/km²)
   - [ONS Geography Portal](https://geoportal.statistics.gov.uk/)

5. **Environment Agency Historic Flood Map**
   - Historical flood extents and events
   - [Data.gov.uk](https://data.gov.uk/dataset/historic-flood-map)

##  Quick Start

### 1. Installation

```bash
# Clone or download the project
cd FloodMapping

# Install Python dependencies
pip install -r requirements.txt

# Optional: Install SHAP for model explainability
pip install shap
```

### 2. Generate Sample Data

```bash
# Create sample data for testing (includes 5 UK regions)
python data_collection.py
```

This creates:
- `data/regions.csv` - Sample UK Local Authority Districts
- `data/weather.csv` - 30 days of weather data
- `data/river_stations.csv` - River monitoring stations
- `data/river_levels.csv` - River level and flow measurements
- `data/flood_events.csv` - Historical flood events
- `data/soil_data.csv` - Soil characteristics

### 3. Train the Model

```bash
# Train the flood risk prediction model
python flood_model.py
```

This will:
- Create SQLite database with UK-specific schema
- Load and process all data
- Train multiple ML models (Random Forest, Gradient Boosting, Logistic Regression)
- Generate performance metrics and visualizations
- Save the trained model

### 4. View Results

Check the `plots/` folder for:
- `feature_importance.png` - Most important flood risk factors
- `roc_curves.png` - Model performance comparison
- `confusion_matrix.png` - Classification accuracy

## 📁 Project Structure

```
FloodMapping/
├── schema.sql              # SQLite database schema
├── flood_model.py          # Main ML model script
├── data_collection.py      # Data collection from UK APIs
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── data/                  # CSV data files
│   ├── regions.csv
│   ├── weather.csv
│   ├── river_stations.csv
│   ├── river_levels.csv
│   ├── flood_events.csv
│   └── soil_data.csv
├── plots/                 # Generated visualizations
│   ├── feature_importance.png
│   ├── roc_curves.png
│   └── confusion_matrix.png
├── flood_model.db         # SQLite database
└── flood_model.pkl        # Trained model
```

## 🔧 Database Schema

The system uses SQLite with UK-specific tables:

- **regions**: UK Local Authority Districts with population density (people/km²)
- **weather**: Daily rainfall (mm), temperature (°C), humidity (%)
- **river_stations**: Monitoring stations with catchment areas (km²)
- **river_levels**: Water levels (m) and flows (m³/s)
- **flood_events**: Historical flood occurrences
- **soil_data**: Soil permeability (mm/hour) and water capacity (mm)

## 🧠 Machine Learning Features

### Input Features (18 total)
- **Weather**: 30-day rainfall averages, maximums, temperature, humidity
- **River**: 30-day flow averages, maximum levels
- **Geography**: Elevation (m), population density (people/km²), river density
- **Engineered**: Rainfall/elevation ratio, flow per area, soil characteristics
- **Historical**: Flood frequency and severity

### Models
- **Random Forest**: Primary model with feature importance
- **Gradient Boosting**: Alternative ensemble method
- **Logistic Regression**: Linear baseline with scaled features

### Evaluation
- **ROC AUC**: Area under the receiver operating characteristic curve
- **Accuracy**: Overall classification accuracy
- **Feature Importance**: Which factors most influence flood risk
- **SHAP Values**: Model explainability (optional)

## 📈 Using Real UK Data

### 1. Download HadUK-Grid Data
```bash
# Visit Met Office HadUK-Grid page
# Download daily rainfall grids for your regions
# Convert to CSV format with region_id, date, rainfall_mm, temperature_c
```

### 2. Collect EA River Data
```python
# Use the data_collection.py script
from data_collection import UKDataCollector

collector = UKDataCollector()
stations = collector.collect_ea_stations(limit=100)
measurements = collector.collect_ea_measurements(station_ids, days_back=30)
```

### 3. Get ONS Population Data
```bash
# Download LAD shapefiles from ONS
# Calculate population density (people/km²)
# Map to your region_ids
```

### 4. Historical Flood Data
```bash
# Download EA Historic Flood Map
# Intersect with your regions to create flood_events.csv
# Include date, region_id, flood_occurred (0/1), severity
```

## 🎛️ Configuration

### Model Parameters
- **Flood Threshold**: Default 0.25 (25% historical flood frequency)
- **Time Windows**: 30 days for weather/river, 365 days for historical
- **Test Split**: 20% for model evaluation

### Data Units
All data uses UK metric units:
- **Rainfall**: mm (millimeters)
- **River Levels**: m (meters)
- **River Flows**: m³/s (cubic meters per second)
- **Population Density**: people/km²
- **Elevation**: m (meters)
- **Soil Permeability**: mm/hour

## 🔍 Model Interpretation

### Key Risk Factors
The model identifies the most important flood risk factors:

1. **Rainfall Intensity**: Maximum 30-day rainfall
2. **River Flow**: Average and maximum river flows
3. **Population Density**: Higher density = higher impact
4. **Elevation**: Lower elevation = higher risk
5. **Soil Permeability**: Lower permeability = higher risk

### Risk Categories
- **Low Risk**: < 25% historical flood frequency
- **High Risk**: ≥ 25% historical flood frequency

## 🚨 Limitations

- **Sample Data**: Current implementation uses synthetic data for demonstration
- **Small Dataset**: 5 regions is insufficient for production use
- **Temporal**: No time series modeling (uses aggregated features)
- **Spatial**: No geospatial analysis or interpolation

## 🔮 Next Steps

### For Production Use
1. **Scale Up**: Collect data for all 300+ UK Local Authority Districts
2. **Time Series**: Implement LSTM or ARIMA for temporal modeling
3. **Geospatial**: Add spatial interpolation and neighborhood effects
4. **Real-time**: Connect to live EA API for real-time predictions
5. **Validation**: Cross-validate with insurance claims data

### Advanced Features
- **Ensemble Methods**: Combine multiple model types
- **Uncertainty Quantification**: Provide confidence intervals
- **Climate Change**: Incorporate future climate projections
- **Infrastructure**: Include flood defenses and drainage systems

## 📚 References

- [Met Office HadUK-Grid](https://www.metoffice.gov.uk/research/climate/maps-and-data/data/haduk-grid)
- [Environment Agency API](https://environment.data.gov.uk/flood-monitoring/doc/reference)
- [NRFA Data](https://nrfa.ceh.ac.uk/)
- [ONS Geography](https://geoportal.statistics.gov.uk/)
- [UK Flood Risk Assessment](https://www.gov.uk/guidance/flood-risk-assessment)

## 📄 License

This project is for educational and research purposes. Please ensure compliance with data source licenses and terms of use.

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Additional UK data sources
- Advanced ML models
- Geospatial analysis
- Real-time monitoring
- Web interface

---

**Note**: This system uses UK metric units throughout. All measurements are in millimeters (mm), meters (m), cubic meters per second (m³/s), and people per square kilometer (people/km²) as per UK standards.
