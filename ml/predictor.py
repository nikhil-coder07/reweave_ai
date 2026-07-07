import joblib
import pandas as pd
import os

BASE = os.path.dirname(__file__)
_models = {}


def _load():
    global _models
    if not _models:
        _models['prod']     = joblib.load(f'{BASE}/models/product_recommender.pkl')
        _models['score']    = joblib.load(f'{BASE}/models/score_predictor.pkl')
        _models['blend']    = joblib.load(f'{BASE}/models/blend_predictor.pkl')
        _models['encoders'] = joblib.load(f'{BASE}/models/encoders.pkl')
        _models['features'] = joblib.load(f'{BASE}/models/features.pkl')


PRODUCT_RULES = {
    ('cotton',    'excellent'): ['Tote Bag','Cushion Cover','Fabric Organizer','Reusable Packaging','Backpack'],
    ('cotton',    'good'):      ['Tote Bag','Cleaning Rag','Cushion Cover','Floor Mat','Fabric Organizer'],
    ('cotton',    'fair'):      ['Cleaning Rag','Floor Mat','Pillow Filling','Industrial Wiping Cloth','Padding'],
    ('cotton',    'poor'):      ['Industrial Wiping Cloth','Cleaning Rag','Padding','Insulation Batting','Yarn Blend'],
    ('polyester', 'excellent'): ['Backpack','Fabric Organizer','Reusable Packaging','Tote Bag','Storage Basket'],
    ('polyester', 'good'):      ['Backpack','Storage Basket','Padding','Car Seat Filling','Fabric Organizer'],
    ('polyester', 'fair'):      ['Padding','Insulation Batting','Car Seat Filling','Pillow Filling','Industrial Wiping Cloth'],
    ('polyester', 'poor'):      ['Insulation Batting','Car Seat Filling','Padding','Yarn Blend','Industrial Wiping Cloth'],
    ('denim',     'excellent'): ['Tote Bag','Backpack','Storage Basket','Cushion Cover','Floor Mat'],
    ('denim',     'good'):      ['Floor Mat','Tote Bag','Storage Basket','Cleaning Rag','Cushion Cover'],
    ('denim',     'fair'):      ['Floor Mat','Cleaning Rag','Industrial Wiping Cloth','Padding','Pet Bed'],
    ('denim',     'poor'):      ['Industrial Wiping Cloth','Cleaning Rag','Yarn Blend','Padding','Insulation Batting'],
    ('wool',      'excellent'): ['Pet Bed','Cushion Cover','Pillow Filling','Fabric Organizer','Insulation Batting'],
    ('wool',      'good'):      ['Pet Bed','Pillow Filling','Insulation Batting','Padding','Cushion Cover'],
    ('wool',      'fair'):      ['Insulation Batting','Padding','Pillow Filling','Yarn Blend','Car Seat Filling'],
    ('wool',      'poor'):      ['Insulation Batting','Yarn Blend','Padding','Car Seat Filling','Industrial Wiping Cloth'],
    ('silk',      'excellent'): ['Fabric Organizer','Cushion Cover','Reusable Packaging','Tote Bag','Pet Bed'],
    ('silk',      'good'):      ['Cushion Cover','Fabric Organizer','Pillow Filling','Pet Bed','Tote Bag'],
    ('silk',      'fair'):      ['Pillow Filling','Pet Bed','Padding','Cushion Cover','Yarn Blend'],
    ('silk',      'poor'):      ['Yarn Blend','Pillow Filling','Padding','Insulation Batting','Cleaning Rag'],
}

DEFAULTS = {
    'fabric_type': 'cotton', 'fiber_ratio': '100% Cotton', 'gsm': 180,
    'weave_type': 'plain', 'fabric_thickness': 1.0, 'stretchability': 'medium',
    'waste_source': 'cutting', 'waste_form': 'offcuts', 'quantity_kg': 100,
    'avg_piece_length_cm': 50, 'avg_piece_width_cm': 50,
    'usable_area_percentage': 70, 'condition': 'good',
    'tear_level': 1, 'stain_level': 1, 'contamination_level': 0,
    'shrinkage_percentage': 3, 'current_color': 'natural',
    'color_family': 'natural', 'dye_type': 'reactive', 'color_fastness': 3,
    'industry_type': 'garment', 'production_stage': 'cutting',
}

CATEGORICAL = [
    'fabric_type', 'weave_type', 'stretchability', 'waste_source',
    'waste_form', 'condition', 'current_color', 'color_family',
    'dye_type', 'industry_type', 'production_stage',
]


def predict(input_data: dict) -> dict:
    """
    Main prediction function called by Django views.
    Safely handles missing or invalid input values using DEFAULTS.
    """
    _load()
    encoders = _models['encoders']
    features = _models['features']

    row = {}
    for col in features:
        raw_val = input_data.get(col)
        if raw_val is None or raw_val == '':
            raw_val = DEFAULTS.get(col, 0)

        if col in CATEGORICAL:
            le = encoders.get(col)
            val_str = str(raw_val)
            if le is not None and val_str in le.classes_:
                row[col] = le.transform([val_str])[0]
            else:
                row[col] = 0
        else:
            try:
                row[col] = float(raw_val)
            except (ValueError, TypeError):
                row[col] = float(DEFAULTS.get(col, 0))

    X = pd.DataFrame([row])[features]

    score = int(_models['score'].predict(X)[0])
    score = max(0, min(100, score))

    blend_enc = _models['blend'].predict(X)[0]
    blend = encoders['optimal_blend_ratio'].inverse_transform([blend_enc])[0]

    # Pure ML prediction — top 5 products by predicted probability
    probs    = _models['prod'].predict_proba(X)[0]
    top5_idx = probs.argsort()[-5:][::-1]
    products = list(encoders['recommended_product_1'].inverse_transform(top5_idx))

    qty = row.get('quantity_kg', 100)

    return {
        'recommended_product_1': products[0],
        'recommended_product_2': products[1],
        'recommended_product_3': products[2],
        'recommended_product_4': products[3],
        'recommended_product_5': products[4],
        'manufacturability_score': score,
        'optimal_blend_ratio': blend,
        'water_saved': f"{int(qty * 8.5)} litres",
        'co2_saved': f"{round(qty * 2.3, 1)} kg",
    }