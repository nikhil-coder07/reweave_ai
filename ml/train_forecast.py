import pandas as pd
import numpy as np
import joblib
import os
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

df = pd.read_csv('ml/forecast_dataset.csv')
print(f"Loaded {len(df)} rows")

CATEGORICAL = ['product_type', 'fabric_type']
NUMERICAL   = ['order_quantity', 'cloth_width_cm', 'gsm', 'area_per_unit_m2']

encoders = {}
df_enc = df.copy()
for col in CATEGORICAL:
    le = LabelEncoder()
    df_enc[col] = le.fit_transform(df[col])
    encoders[col] = le

FEATURES = CATEGORICAL + NUMERICAL
X = df_enc[FEATURES]

os.makedirs('ml/models', exist_ok=True)

TARGETS = [
    'total_waste_kg',
    'cutting_offcuts_kg',
    'selvage_edges_kg',
    'defect_rejection_kg',
    'stitching_trimmings_kg',
]

models = {}
for target in TARGETS:
    print(f"\nTraining model for {target}...")
    y = df[target]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    model = RandomForestRegressor(
        n_estimators=300, max_depth=14,
        min_samples_leaf=3, random_state=42
    )
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    r2  = r2_score(y_test, preds)
    print(f"  MAE: {mae:.2f} kg  |  R²: {r2:.3f}")
    models[target] = model

joblib.dump(models,   'ml/models/forecast_models.pkl')
joblib.dump(encoders, 'ml/models/forecast_encoders.pkl')
joblib.dump(FEATURES, 'ml/models/forecast_features.pkl')
print("\n✅ All forecast models saved to ml/models/")