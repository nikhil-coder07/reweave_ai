import pandas as pd
import numpy as np
import joblib
import os
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, mean_absolute_error

df = pd.read_csv('ml/textile_waste_dataset.csv')
print(f"Loaded {len(df)} rows")

CATEGORICAL = ['fabric_type','weave_type','stretchability','waste_source',
               'waste_form','condition','current_color','color_family',
               'dye_type','industry_type','production_stage']

NUMERICAL = ['gsm','fabric_thickness','quantity_kg','avg_piece_length_cm',
             'avg_piece_width_cm','usable_area_percentage','tear_level',
             'stain_level','contamination_level','shrinkage_percentage','color_fastness']

encoders = {}
df_enc = df.copy()

for col in CATEGORICAL:
    le = LabelEncoder()
    df_enc[col] = le.fit_transform(df[col].astype(str))
    encoders[col] = le

FEATURES = CATEGORICAL + NUMERICAL
X = df_enc[FEATURES]

os.makedirs('ml/models', exist_ok=True)

# ── MODEL 1: Product Recommender ──
print("\nTraining Product Recommender...")
le_prod = LabelEncoder()
y_prod = le_prod.fit_transform(df['recommended_product_1'])
encoders['recommended_product_1'] = le_prod

X_train, X_test, y_train, y_test = train_test_split(
    X, y_prod, test_size=0.2, random_state=42, stratify=y_prod
)
model_prod = RandomForestClassifier(
    n_estimators=400, max_depth=16, min_samples_leaf=3, random_state=42
)
model_prod.fit(X_train, y_train)
acc = accuracy_score(y_test, model_prod.predict(X_test))
print(f"  Product Recommender Accuracy: {acc:.2%}")

# ── MODEL 2: Manufacturability Score ──
print("\nTraining Manufacturability Score Predictor...")
y_score = df['manufacturability_score']
X_train2, X_test2, y_train2, y_test2 = train_test_split(X, y_score, test_size=0.2, random_state=42)
model_score = RandomForestRegressor(
    n_estimators=400, max_depth=16, min_samples_leaf=3, random_state=42
)
model_score.fit(X_train2, y_train2)
mae = mean_absolute_error(y_test2, model_score.predict(X_test2))
print(f"  Score MAE: {mae:.2f} points")

# ── MODEL 3: Blend Ratio Classifier ──
print("\nTraining Blend Ratio Classifier...")
le_blend = LabelEncoder()
y_blend = le_blend.fit_transform(df['optimal_blend_ratio'])
encoders['optimal_blend_ratio'] = le_blend

X_train3, X_test3, y_train3, y_test3 = train_test_split(
    X, y_blend, test_size=0.2, random_state=42, stratify=y_blend
)
model_blend = RandomForestClassifier(n_estimators=200, max_depth=10, random_state=42)
model_blend.fit(X_train3, y_train3)
acc3 = accuracy_score(y_test3, model_blend.predict(X_test3))
print(f"  Blend Ratio Accuracy: {acc3:.2%}")

# ── SAVE ──
joblib.dump(model_prod,  'ml/models/product_recommender.pkl')
joblib.dump(model_score, 'ml/models/score_predictor.pkl')
joblib.dump(model_blend, 'ml/models/blend_predictor.pkl')
joblib.dump(encoders,    'ml/models/encoders.pkl')
joblib.dump(FEATURES,    'ml/models/features.pkl')

print("\n✅ All models retrained and saved to ml/models/")