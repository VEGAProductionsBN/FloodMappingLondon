-- UK Flood Mapping Database Schema
-- SQLite database with UK-specific metrics (mm, m, m³/s, people/km²)
-- Run with: sqlite3 flood_model.db < schema.sql

PRAGMA foreign_keys = ON;

-- UK administrative regions (Local Authority Districts)
CREATE TABLE regions (
    region_id INTEGER PRIMARY KEY,           -- ONS LAD code or custom id
    region_name TEXT NOT NULL,
    population_density REAL,                 -- people per km^2
    avg_elevation_m REAL,                    -- metres
    area_km2 REAL,
    lat_centroid REAL,
    lon_centroid REAL,
    river_km_density REAL                    -- km of river per km^2
);

-- Weather data from HadUK-Grid (Met Office)
CREATE TABLE weather (
    weather_id INTEGER PRIMARY KEY AUTOINCREMENT,
    region_id INTEGER NOT NULL,
    date DATE NOT NULL,
    rainfall_mm REAL,                        -- daily rainfall in mm
    temperature_c REAL,                      -- °C
    humidity_pct REAL,                       -- %
    FOREIGN KEY(region_id) REFERENCES regions(region_id)
);

-- River monitoring stations (EA/NRFA)
CREATE TABLE river_stations (
    station_id TEXT PRIMARY KEY,             -- station code from EA / NRFA
    station_name TEXT,
    region_id INTEGER,                       -- nearest region_id (map externally)
    river_name TEXT,
    lat REAL,
    lon REAL,
    catchment_area_km2 REAL,                 -- catchment area in km²
    FOREIGN KEY(region_id) REFERENCES regions(region_id)
);

-- River level and flow measurements
CREATE TABLE river_levels (
    rl_id INTEGER PRIMARY KEY AUTOINCREMENT,
    station_id TEXT NOT NULL,
    date_time DATETIME NOT NULL,
    level_m REAL,                            -- water level in metres
    flow_m3s REAL,                           -- flow in m^3/s (where available)
    quality INTEGER,                          -- data quality flag
    FOREIGN KEY(station_id) REFERENCES river_stations(station_id)
);

-- Historical flood events (from EA Historic Flood Map)
CREATE TABLE flood_events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    region_id INTEGER NOT NULL,
    date DATE NOT NULL,
    flood_occurred INTEGER NOT NULL,         -- 1 = flood, 0 = none
    severity REAL,                           -- flood severity (0-1 scale)
    source TEXT,                             -- data source (EA, insurance, etc.)
    notes TEXT,
    FOREIGN KEY(region_id) REFERENCES regions(region_id)
);

-- Soil and land use data (optional enhancement)
CREATE TABLE soil_data (
    soil_id INTEGER PRIMARY KEY AUTOINCREMENT,
    region_id INTEGER NOT NULL,
    soil_type TEXT,                          -- soil classification
    permeability_mmh REAL,                   -- permeability in mm/hour
    water_capacity_mm REAL,                  -- water holding capacity in mm
    FOREIGN KEY(region_id) REFERENCES regions(region_id)
);

-- Aggregated view for ML (region-level features)
CREATE VIEW IF NOT EXISTS flood_features AS
SELECT
    r.region_id,
    r.region_name,
    r.population_density,
    r.avg_elevation_m,
    r.area_km2,
    r.river_km_density,
    
    -- Weather aggregates (30-day rolling window)
    AVG(w.rainfall_mm) AS avg_rainfall_30d,
    MAX(w.rainfall_mm) AS max_rainfall_30d,
    SUM(w.rainfall_mm) AS total_rainfall_30d,
    AVG(w.temperature_c) AS avg_temp_30d,
    AVG(w.humidity_pct) AS avg_humidity_30d,
    
    -- River aggregates (30-day rolling means per region)
    AVG(rl.flow_m3s) AS avg_flow_30d,
    MAX(rl.flow_m3s) AS max_flow_30d,
    AVG(rl.level_m) AS avg_level_30d,
    MAX(rl.level_m) AS max_level_30d,
    
    -- Engineered features
    (AVG(w.rainfall_mm) / NULLIF(r.avg_elevation_m, 0)) AS rainfall_over_elev,
    (AVG(rl.flow_m3s) / NULLIF(r.area_km2, 0)) AS flow_per_area,
    (r.population_density * r.area_km2) AS total_population,
    
    -- Historical flood frequency (1-year window)
    (CAST(SUM(f.flood_occurred) AS FLOAT) / NULLIF(COUNT(f.event_id), 0)) AS flood_frequency,
    AVG(f.severity) AS avg_flood_severity,
    
    -- Soil features (if available)
    AVG(s.permeability_mmh) AS avg_soil_permeability,
    AVG(s.water_capacity_mm) AS avg_water_capacity

FROM regions r
LEFT JOIN weather w ON r.region_id = w.region_id 
    AND date(w.date) >= date('now', '-30 days')
LEFT JOIN river_stations rs ON rs.region_id = r.region_id
LEFT JOIN river_levels rl ON rl.station_id = rs.station_id 
    AND date(rl.date_time) >= date('now', '-30 days')
LEFT JOIN flood_events f ON f.region_id = r.region_id 
    AND date(f.date) >= date('now', '-365 days')
LEFT JOIN soil_data s ON s.region_id = r.region_id
GROUP BY r.region_id, r.region_name, r.population_density, 
         r.avg_elevation_m, r.area_km2, r.river_km_density;

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_weather_region_date ON weather(region_id, date);
CREATE INDEX IF NOT EXISTS idx_river_levels_station_datetime ON river_levels(station_id, date_time);
CREATE INDEX IF NOT EXISTS idx_flood_events_region_date ON flood_events(region_id, date);
CREATE INDEX IF NOT EXISTS idx_river_stations_region ON river_stations(region_id);
