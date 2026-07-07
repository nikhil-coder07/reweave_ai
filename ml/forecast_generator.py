import pandas as pd
import numpy as np
import random
import os

random.seed(42)
np.random.seed(42)

PRODUCT_TYPES = ['T-Shirt', 'Trouser', 'Jacket', 'Saree', 'Bed Sheet',
                 'Curtain', 'Towel', 'Denim Jeans', 'Kurta', 'Sportswear']

FABRIC_TYPES = ['cotton', 'polyester', 'denim', 'silk', 'linen',
                'wool', 'nylon', 'rayon', 'jute', 'canvas']

# Waste % per product type (from/to range based on industry averages)
WASTE_RATES = {
    'T-Shirt':     (0.10, 0.18),
    'Trouser':     (0.12, 0.20),
    'Jacket':      (0.15, 0.25),
    'Saree':       (0.04, 0.08),
    'Bed Sheet':   (0.03, 0.07),
    'Curtain':     (0.05, 0.10),
    'Towel':       (0.06, 0.12),
    'Denim Jeans': (0.14, 0.22),
    'Kurta':       (0.08, 0.15),
    'Sportswear':  (0.11, 0.19),
}

# Fabric weight (GSM) → kg per unit estimate
FABRIC_WEIGHT_GSM = {
    'cotton': 180, 'polyester': 120, 'denim': 380, 'silk': 80,
    'linen': 200, 'wool': 300, 'nylon': 100, 'rayon': 130,
    'jute': 250, 'canvas': 350,
}

WASTE_CATEGORIES = ['cutting_offcuts', 'selvage_edges',
                    'defect_rejection', 'stitching_trimmings']

# How total waste splits across categories per product type
WASTE_SPLIT = {
    'T-Shirt':     [0.45, 0.20, 0.20, 0.15],
    'Trouser':     [0.40, 0.20, 0.25, 0.15],
    'Jacket':      [0.38, 0.18, 0.28, 0.16],
    'Saree':       [0.20, 0.50, 0.20, 0.10],
    'Bed Sheet':   [0.15, 0.55, 0.20, 0.10],
    'Curtain':     [0.20, 0.50, 0.18, 0.12],
    'Towel':       [0.25, 0.45, 0.18, 0.12],
    'Denim Jeans': [0.42, 0.20, 0.25, 0.13],
    'Kurta':       [0.38, 0.22, 0.25, 0.15],
    'Sportswear':  [0.40, 0.20, 0.25, 0.15],
}


def generate_row():
    product   = random.choice(PRODUCT_TYPES)
    fabric    = random.choice(FABRIC_TYPES)
    quantity  = random.randint(100, 10000)
    width_cm  = random.choice([90, 115, 150, 180])
    gsm       = FABRIC_WEIGHT_GSM[fabric] + random.randint(-20, 20)

    # Fabric consumption per unit (m²) — estimated from product type
    area_per_unit = {
        'T-Shirt': 1.4, 'Trouser': 2.2, 'Jacket': 2.8, 'Saree': 6.0,
        'Bed Sheet': 4.5, 'Curtain': 5.0, 'Towel': 0.8,
        'Denim Jeans': 2.3, 'Kurta': 2.5, 'Sportswear': 1.6,
    }[product]

    # Wider cloth = slightly less waste (better nesting)
    width_factor = 1.0 - ((width_cm - 90) / 90) * 0.08
    waste_rate   = random.uniform(*WASTE_RATES[product]) * width_factor

    total_fabric_kg = (area_per_unit * quantity * gsm) / 10000
    total_waste_kg  = round(total_fabric_kg * waste_rate, 2)

    split = WASTE_SPLIT[product]
    noise = [random.gauss(0, 0.02) for _ in range(4)]
    split_noisy = [max(0, s + n) for s, n in zip(split, noise)]
    split_sum = sum(split_noisy)
    split_norm = [s / split_sum for s in split_noisy]

    return {
        'product_type':     product,
        'fabric_type':      fabric,
        'order_quantity':   quantity,
        'cloth_width_cm':   width_cm,
        'gsm':              gsm,
        'area_per_unit_m2': area_per_unit,
        'total_fabric_kg':  round(total_fabric_kg, 2),
        'waste_rate_pct':   round(waste_rate * 100, 2),
        'total_waste_kg':   total_waste_kg,
        'cutting_offcuts_kg':      round(total_waste_kg * split_norm[0], 2),
        'selvage_edges_kg':        round(total_waste_kg * split_norm[1], 2),
        'defect_rejection_kg':     round(total_waste_kg * split_norm[2], 2),
        'stitching_trimmings_kg':  round(total_waste_kg * split_norm[3], 2),
    }


def generate_dataset(n=3000, path='ml/forecast_dataset.csv'):
    rows = [generate_row() for _ in range(n)]
    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    print(f"✅ Generated {n} rows → {path}")
    print(f"Waste range: {df['total_waste_kg'].min():.1f} – {df['total_waste_kg'].max():.1f} kg")
    print(f"Products: {df['product_type'].value_counts().to_dict()}")
    return df


if __name__ == '__main__':
    generate_dataset(3000)
    