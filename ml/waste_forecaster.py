import joblib
import pandas as pd
import os

BASE = os.path.dirname(__file__)
_cache = {}

AREA_MAP = {
    'T-Shirt': 1.4, 'Trouser': 2.2, 'Jacket': 2.8, 'Saree': 6.0,
    'Bed Sheet': 4.5, 'Curtain': 5.0, 'Towel': 0.8,
    'Denim Jeans': 2.3, 'Kurta': 2.5, 'Sportswear': 1.6,
}

GSM_MAP = {
    'cotton': 180, 'polyester': 120, 'denim': 380, 'silk': 80,
    'linen': 200, 'wool': 300, 'nylon': 100, 'rayon': 130,
    'jute': 250, 'canvas': 350,
}


def _load():
    global _cache
    if not _cache:
        _cache['models']   = joblib.load(f'{BASE}/models/forecast_models.pkl')
        _cache['encoders'] = joblib.load(f'{BASE}/models/forecast_encoders.pkl')
        _cache['features'] = joblib.load(f'{BASE}/models/forecast_features.pkl')


def forecast(product_type, fabric_type, order_quantity,
             cloth_width_cm, start_date=None):
    _load()
    models   = _cache['models']
    encoders = _cache['encoders']
    features = _cache['features']

    gsm            = GSM_MAP.get(fabric_type.lower(), 180)
    area_per_unit  = AREA_MAP.get(product_type, 2.0)

    row = {}
    for col in features:
        if col == 'product_type':
            le = encoders['product_type']
            row[col] = le.transform([product_type])[0] if product_type in le.classes_ else 0
        elif col == 'fabric_type':
            le = encoders['fabric_type']
            row[col] = le.transform([fabric_type.lower()])[0] if fabric_type.lower() in le.classes_ else 0
        elif col == 'order_quantity':
            row[col] = float(order_quantity)
        elif col == 'cloth_width_cm':
            row[col] = float(cloth_width_cm)
        elif col == 'gsm':
            row[col] = float(gsm)
        elif col == 'area_per_unit_m2':
            row[col] = float(area_per_unit)

    X = pd.DataFrame([row])[features]

    total       = max(0, round(models['total_waste_kg'].predict(X)[0], 1))
    cutting     = max(0, round(models['cutting_offcuts_kg'].predict(X)[0], 1))
    selvage     = max(0, round(models['selvage_edges_kg'].predict(X)[0], 1))
    defect      = max(0, round(models['defect_rejection_kg'].predict(X)[0], 1))
    stitching   = max(0, round(models['stitching_trimmings_kg'].predict(X)[0], 1))

    total_fabric = round((area_per_unit * int(order_quantity) * gsm) / 10000, 1)
    waste_rate   = round((total / total_fabric * 100), 1) if total_fabric > 0 else 0

    categories = [
        {'type': 'Cutting Offcuts',      'amount': cutting,   'pct': round(cutting/total*100,1)   if total else 0, 'reuse': 'Cleaning rags, insulation batting'},
        {'type': 'Selvage Edges',        'amount': selvage,   'pct': round(selvage/total*100,1)   if total else 0, 'reuse': 'Yarn blending, floor mat filling'},
        {'type': 'Defect Rejections',    'amount': defect,    'pct': round(defect/total*100,1)    if total else 0, 'reuse': 'Stuffing, padding, pet beds'},
        {'type': 'Stitching Trimmings',  'amount': stitching, 'pct': round(stitching/total*100,1) if total else 0, 'reuse': 'Industrial wiping cloth'},
    ]
    categories.sort(key=lambda x: x['amount'], reverse=True)

    if waste_rate < 8:
        tip = f"Predicted waste rate of {waste_rate}% is excellent — well below industry average of 15%."
    elif waste_rate < 15:
        tip = (f"Predicted waste rate of {waste_rate}% is near industry average. "
               f"Consider wider cloth rolls to improve nesting and reduce cutting offcuts.")
    else:
        tip = (f"Predicted waste rate of {waste_rate}% is above average. "
               f"Pre-arrange reuse buyers via the Marketplace before production begins.")

    return {
        'product_type':    product_type,
        'fabric_type':     fabric_type,
        'order_quantity':  order_quantity,
        'total_fabric_kg': total_fabric,
        'total_waste_kg':  total,
        'waste_rate_pct':  waste_rate,
        'categories':      categories,
        'tip':             tip,
        'water_at_risk':   f"{int(total * 100)} litres",
        'co2_at_risk':     f"{round(total * 3.6, 1)} kg CO₂",
    }