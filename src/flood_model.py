#!/usr/bin/env python3
"""
UK Flood Risk Prediction Model
==============================

A machine learning system for predicting flood risk in UK regions using:
- HadUK-Grid weather data (rainfall in mm, temperature in °C)
- Environment Agency river data (levels in m, flows in m³/s)
- ONS population density (people/km²)
- Historical flood events

Units: All measurements use UK metric units (mm, m, m³/s, people/km²)

Author: BenMakel
Date: 2025
"""

import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# ML imports
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (classification_report, accuracy_score, roc_auc_score, 
                           roc_curve, confusion_matrix, precision_recall_curve)
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns

# Optional: SHAP for explainability
try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False
    print("SHAP not available. Install with: pip install shap")

# Configuration
DB_PATH = "flood_model.db"
DATA_FOLDER = "data"
PLOTS_FOLDER = "plots"

class FloodRiskModel:
    """UK Flood Risk Prediction Model using UK data sources and metrics."""
    
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = None
        self.feature_importance = None
        
    def create_db_and_load_csvs(self, csv_folder=DATA_FOLDER):
        """Create database and load CSV files into SQLite tables."""
        conn = sqlite3.connect(self.db_path)
        
        # Create schema
        schema_path = Path("schema.sql")
        if schema_path.exists():
            sql_schema = schema_path.read_text()
            conn.executescript(sql_schema)
            print("[OK] Database schema created")
        else:
            print("⚠ Warning: schema.sql not found")
            
        # Load CSVs
        p = Path(csv_folder)
        files = {
            "regions": p / "regions.csv",
            "weather": p / "weather.csv", 
            "river_stations": p / "river_stations.csv",
            "river_levels": p / "river_levels.csv",
            "flood_events": p / "flood_events.csv",
            "soil_data": p / "soil_data.csv"
        }
        
        for table, file_path in files.items():
            if file_path.exists():
                print(f"Loading {file_path} into {table}...")
                df = pd.read_csv(file_path)
                df.to_sql(table, conn, if_exists="append", index=False)
                print(f"[OK] Loaded {len(df)} rows into {table}")
            else:
                print(f"⚠ Warning: {file_path} not found")
                
        conn.commit()
        conn.close()
        print("[OK] Database setup complete")
        
    def load_features(self):
        """Load aggregated features from the flood_features view."""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT * FROM flood_features;", conn)
        conn.close()
        
        print(f"[OK] Loaded {len(df)} regions with features")
        return df
        
    def prepare_labels(self, df, flood_threshold=0.25):
        """Create binary flood risk labels from historical flood frequency."""
        df = df.copy()
        df['flood_frequency'] = df['flood_frequency'].fillna(0.0)
        df['label'] = (df['flood_frequency'] > flood_threshold).astype(int)
        
        # Print label distribution
        label_counts = df['label'].value_counts()
        print(f"Label distribution:")
        print(f"  No flood risk (0): {label_counts.get(0, 0)} regions")
        print(f"  Flood risk (1): {label_counts.get(1, 0)} regions")
        print(f"  Flood threshold: {flood_threshold}")
        
        return df
        
    def get_feature_list(self):
        """Define the feature columns for ML model."""
        return [
            'avg_rainfall_30d',
            'max_rainfall_30d', 
            'total_rainfall_30d',
            'avg_temp_30d',
            'avg_humidity_30d',
            'avg_flow_30d',
            'max_flow_30d',
            'avg_level_30d',
            'max_level_30d',
            'avg_elevation_m',
            'population_density',
            'river_km_density',
            'rainfall_over_elev',
            'flow_per_area',
            'total_population',
            'avg_flood_severity',
            'avg_soil_permeability',
            'avg_water_capacity'
        ]
        
    def prepare_features(self, df):
        """Prepare feature matrix and handle missing values."""
        features = self.get_feature_list()
        
        # Ensure all features exist
        for feature in features:
            if feature not in df.columns:
                df[feature] = 0.0
                print(f"⚠ Warning: {feature} not found, filled with 0.0")
                
        # Fill missing values
        X = df[features].fillna(0.0)
        y = df['label']
        
        # Remove infinite values
        X = X.replace([np.inf, -np.inf], 0.0)
        
        self.feature_names = features
        print(f"[OK] Prepared {X.shape[1]} features for {X.shape[0]} regions")
        
        return X, y
        
    def train_and_evaluate(self, df, test_size=0.2, random_state=42):
        """Train multiple models and evaluate performance."""
        X, y = self.prepare_features(df)
        
        # Handle small datasets - use all data for training if too small
        if len(X) < 10:
            print(f"Small dataset ({len(X)} samples) - using all data for training")
            X_train, X_test, y_train, y_test = X, X, y, y
        else:
            # Check if we can stratify
            min_class_count = min(y.value_counts())
            if min_class_count < 2:
                print("Cannot stratify - using random split")
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=test_size, random_state=random_state
                )
            else:
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=test_size, random_state=random_state, stratify=y
                )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Define models to test
        models = {
            'Random Forest': RandomForestClassifier(
                n_estimators=200, 
                random_state=random_state, 
                class_weight='balanced',
                max_depth=10
            ),
            'Gradient Boosting': GradientBoostingClassifier(
                n_estimators=200,
                random_state=random_state,
                max_depth=6
            ),
            'Logistic Regression': LogisticRegression(
                random_state=random_state,
                class_weight='balanced',
                max_iter=1000
            )
        }
        
        results = {}
        
        for name, model in models.items():
            print(f"\n--- Training {name} ---")
            
            # Use scaled features for logistic regression
            if name == 'Logistic Regression':
                model.fit(X_train_scaled, y_train)
                y_pred = model.predict(X_test_scaled)
                y_proba = model.predict_proba(X_test_scaled)[:, 1]
            else:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                y_proba = model.predict_proba(X_test)[:, 1]
                
            # Calculate metrics
            accuracy = accuracy_score(y_test, y_pred)
            roc_auc = roc_auc_score(y_test, y_proba)
            
            print(f"Accuracy: {accuracy:.3f}")
            print(f"ROC AUC: {roc_auc:.3f}")
            
            results[name] = {
                'model': model,
                'accuracy': accuracy,
                'roc_auc': roc_auc,
                'y_test': y_test,
                'y_pred': y_pred,
                'y_proba': y_proba
            }
            
        # Select best model
        best_model_name = max(results.keys(), key=lambda k: results[k]['roc_auc'])
        self.model = results[best_model_name]['model']
        
        print(f"\n[OK] Best model: {best_model_name}")
        print(f"  ROC AUC: {results[best_model_name]['roc_auc']:.3f}")
        
        return results
        
    def plot_results(self, results):
        """Create visualization plots for model evaluation."""
        Path(PLOTS_FOLDER).mkdir(exist_ok=True)
        
        # 1. Feature importance (for tree-based models)
        if hasattr(self.model, 'feature_importances_'):
            self.feature_importance = self.model.feature_importances_
            
            plt.figure(figsize=(10, 8))
            indices = np.argsort(self.feature_importance)[::-1]
            plt.barh(range(len(self.feature_names)), 
                    self.feature_importance[indices],
                    tick_label=[self.feature_names[i] for i in indices])
            plt.title("Feature Importances - Flood Risk Model")
            plt.xlabel("Importance")
            plt.tight_layout()
            plt.savefig(f"{PLOTS_FOLDER}/feature_importance.png", dpi=300, bbox_inches='tight')
            plt.show()
            
        # 2. ROC Curves for all models
        plt.figure(figsize=(8, 6))
        for name, result in results.items():
            fpr, tpr, _ = roc_curve(result['y_test'], result['y_proba'])
            plt.plot(fpr, tpr, label=f"{name} (AUC={result['roc_auc']:.3f})")
            
        plt.plot([0, 1], [0, 1], 'k--', label='Random')
        plt.xlabel("False Positive Rate")
        plt.ylabel("True Positive Rate")
        plt.title("ROC Curves - Flood Risk Models")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.savefig(f"{PLOTS_FOLDER}/roc_curves.png", dpi=300, bbox_inches='tight')
        plt.show()
        
        # 3. Confusion Matrix for best model
        best_result = max(results.values(), key=lambda r: r['roc_auc'])
        cm = confusion_matrix(best_result['y_test'], best_result['y_pred'])
        
        plt.figure(figsize=(6, 5))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                   xticklabels=['No Risk', 'Flood Risk'],
                   yticklabels=['No Risk', 'Flood Risk'])
        plt.title("Confusion Matrix - Best Model")
        plt.ylabel("True Label")
        plt.xlabel("Predicted Label")
        plt.savefig(f"{PLOTS_FOLDER}/confusion_matrix.png", dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"[OK] Plots saved to {PLOTS_FOLDER}/")
        
    def explain_predictions(self, X_sample=None, n_samples=10):
        """Generate SHAP explanations if available."""
        if not SHAP_AVAILABLE:
            print("SHAP not available. Install with: pip install shap")
            return
            
        if self.model is None:
            print("No model trained yet")
            return
            
        # Use sample data if not provided
        if X_sample is None:
            conn = sqlite3.connect(self.db_path)
            df = pd.read_sql_query("SELECT * FROM flood_features LIMIT ?;", 
                                 conn, params=[n_samples])
            conn.close()
            X_sample, _ = self.prepare_features(df)
            
        # Create SHAP explainer
        if hasattr(self.model, 'predict_proba'):
            explainer = shap.TreeExplainer(self.model)
            shap_values = explainer.shap_values(X_sample)
            
            # Summary plot
            plt.figure(figsize=(10, 8))
            shap.summary_plot(shap_values, X_sample, 
                            feature_names=self.feature_names, show=False)
            plt.title("SHAP Feature Impact Summary")
            plt.tight_layout()
            plt.savefig(f"{PLOTS_FOLDER}/shap_summary.png", dpi=300, bbox_inches='tight')
            plt.show()
            
            print("[OK] SHAP explanations generated")
            
    def predict_risk(self, region_data):
        """Predict flood risk for new region data."""
        if self.model is None:
            raise ValueError("Model not trained yet")
            
        # Prepare features
        X, _ = self.prepare_features(region_data)
        
        # Make predictions
        if hasattr(self.model, 'predict_proba'):
            probabilities = self.model.predict_proba(X)[:, 1]
            predictions = self.model.predict(X)
        else:
            predictions = self.model.predict(X)
            probabilities = None
            
        return predictions, probabilities
        
    def save_model(self, filename="flood_model.pkl"):
        """Save trained model and scaler."""
        import pickle
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'feature_importance': self.feature_importance
        }
        
        with open(filename, 'wb') as f:
            pickle.dump(model_data, f)
            
        print(f"[OK] Model saved to {filename}")
        
    def load_model(self, filename="flood_model.pkl"):
        """Load trained model and scaler."""
        import pickle
        
        with open(filename, 'rb') as f:
            model_data = pickle.load(f)
            
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.feature_importance = model_data['feature_importance']
        
        print(f"[OK] Model loaded from {filename}")


def main():
    """Main execution function."""
    print("UK Flood Risk Prediction Model")
    print("=" * 40)
    
    # Initialize model
    model = FloodRiskModel()
    
    # Create database and load data
    print("\n1. Setting up database...")
    model.create_db_and_load_csvs()
    
    # Load features
    print("\n2. Loading features...")
    df = model.load_features()
    
    if len(df) == 0:
        print("⚠ No data found. Please ensure CSV files are in the data/ folder")
        return
        
    # Prepare labels
    print("\n3. Preparing labels...")
    df = model.prepare_labels(df, flood_threshold=0.25)
    
    # Train and evaluate models
    print("\n4. Training models...")
    results = model.train_and_evaluate(df)
    
    # Create visualizations
    print("\n5. Creating visualizations...")
    model.plot_results(results)
    
    # Generate SHAP explanations
    print("\n6. Generating explanations...")
    model.explain_predictions()
    
    # Save model
    print("\n7. Saving model...")
    model.save_model()
    
    print("\n[OK] Flood risk model training complete!")
    print(f"Check the {PLOTS_FOLDER}/ folder for visualizations")


if __name__ == "__main__":
    main()
