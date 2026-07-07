import pandas as pd
import numpy as np
import random
import os

random.seed(42)
np.random.seed(42)

FABRIC_TYPES = ['cotton', 'polyester', 'denim', 'silk', 'linen', 'wool',
                'nylon', 'rayon', 'jute', 'canvas']
WEAVE_TYPES = ['plain', 'twill', 'satin', 'knit', 'non-woven']
WASTE_SOURCES = ['cutting', 'stitching', 'dyeing', 'finishing', 'defect_rejection']
WASTE_FORMS = ['offcuts', 'selvage', 'trimmings', 'scraps', 'rejected_rolls']
CONDITIONS = ['excellent', 'good', 'fair', 'poor']
COLOR_FAMILIES = ['blue', 'green', 'red', 'yellow', 'black', 'white',
                  'brown', 'grey', 'orange', 'purple', 'multicolor', 'natural']
DYE_TYPES = ['reactive', 'acid', 'vat', 'natural', 'disperse', 'undyed']
INDUSTRY_TYPES = ['garment', 'home_textile', 'technical_textile',
                  'denim', 'sportswear', 'upholstery']
PRODUCTION_STAGES = ['pre_production', 'cutting', 'stitching',
                     'finishing', 'quality_control']

PRODUCT_CATEGORIES = [
    'Tote Bag', 'Backpack', 'Cushion Cover', 'Pillow Filling',
    'Cleaning Rag', 'Floor Mat', 'Storage Basket', 'Fabric Organizer',
    'Reusable Packaging', 'Pet Bed', 'Padding', 'Insulation Batting',
    'Yarn Blend', 'Car Seat Filling', 'Industrial Wiping Cloth'
]

# ── DETERMINISTIC RULES (used to LABEL the dataset, not used at inference) ──
RULES = {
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
    ('silk',      'excellent'): ['Fabric Organizer','Cushion Cover','Reusable Packaging','Tote Bag','Pet Bed'],
    ('silk',      'good'):      ['Cushion Cover','Fabric Organizer','Pillow Filling','Pet Bed','Tote Bag'],
    ('silk',      'fair'):      ['Pillow Filling','Pet Bed','Padding','Cushion Cover','Yarn Blend'],
    ('silk',      'poor'):      ['Yarn Blend','Pillow Filling','Padding','Insulation Batting','Cleaning Rag'],
    ('wool',      'excellent'): ['Pet Bed','Cushion Cover','Pillow Filling','Fabric Organizer','Insulation Batting'],
    ('wool',      'good'):      ['Pet Bed','Pillow Filling','Insulation Batting','Padding','Cushion Cover'],
    ('wool',      'fair'):      ['Insulation Batting','Padding','Pillow Filling','Yarn Blend','Car Seat Filling'],
    ('wool',      'poor'):      ['Insulation Batting','Yarn Blend','Padding','Car Seat Filling','Industrial Wiping Cloth'],
    ('linen',     'excellent'): ['Tote Bag','Cushion Cover','Storage Basket','Reusable Packaging','Fabric Organizer'],
    ('linen',     'good'):      ['Tote Bag','Cushion Cover','Floor Mat','Storage Basket','Cleaning Rag'],
    ('linen',     'fair'):      ['Floor Mat','Cleaning Rag','Industrial Wiping Cloth','Padding','Pillow Filling'],
    ('linen',     'poor'):      ['Industrial Wiping Cloth','Cleaning Rag','Yarn Blend','Padding','Insulation Batting'],
    ('nylon',     'excellent'): ['Backpack','Reusable Packaging','Fabric Organizer','Storage Basket','Tote Bag'],
    ('nylon',     'good'):      ['Backpack','Storage Basket','Car Seat Filling','Padding','Fabric Organizer'],
    ('nylon',     'fair'):      ['Car Seat Filling','Padding','Insulation Batting','Industrial Wiping Cloth','Yarn Blend'],
    ('nylon',     'poor'):      ['Insulation Batting','Car Seat Filling','Yarn Blend','Industrial Wiping Cloth','Padding'],
    ('jute',      'excellent'): ['Storage Basket','Floor Mat','Tote Bag','Reusable Packaging','Fabric Organizer'],
    ('jute',      'good'):      ['Floor Mat','Storage Basket','Cleaning Rag','Industrial Wiping Cloth','Tote Bag'],
    ('jute',      'fair'):      ['Industrial Wiping Cloth','Floor Mat','Cleaning Rag','Padding','Yarn Blend'],
    ('jute',      'poor'):      ['Industrial Wiping Cloth','Yarn Blend','Padding','Cleaning Rag','Insulation Batting'],
    ('canvas',    'excellent'): ['Tote Bag','Backpack','Storage Basket','Floor Mat','Reusable Packaging'],
    ('canvas',    'good'):      ['Tote Bag','Floor Mat','Storage Basket','Cleaning Rag','Backpack'],
    ('canvas',    'fair'):      ['Floor Mat','Cleaning Rag','Industrial Wiping Cloth','Padding','Pet Bed'],
    ('canvas',    'poor'):      ['Industrial Wiping Cloth','Cleaning Rag','Padding','Yarn Blend','Insulation Batting'],
    ('rayon',     'excellent'): ['Cushion Cover','Fabric Organizer','Tote Bag','Reusable Packaging','Pet Bed'],
    ('rayon',     'good'):      ['Cushion Cover','Pillow Filling','Pet Bed','Tote Bag','Cleaning Rag'],
    ('rayon',     'fair'):      ['Pillow Filling','Cleaning Rag','Padding','Pet Bed','Industrial Wiping Cloth'],
    ('rayon',     'poor'):      ['Yarn Blend','Industrial Wiping Cloth','Padding','Cleaning Rag','Insulation Batting'],
}

BLEND_RATIOS = {
    'excellent': '80:20 primary:binder',
    'good':      '70:30 primary:binder',
    'fair':      '60:40 primary:secondary',
    'poor':      '50:50 recycled blend',
}


def manufacturability_score(fabric, condition, qty, usable_pct, tear, stain, contamination):
    """Deterministic score with small, controlled noise (not huge random swings)."""
    base = {'excellent': 88, 'good': 72, 'fair': 52, 'poor': 30}[condition]
    premium = {'silk': 8, 'cotton': 5, 'linen': 4, 'wool': 3,
                'denim': 2, 'canvas': 2, 'polyester': 1,
                'nylon': 1, 'rayon': 0, 'jute': -2}
    base += premium.get(fabric, 0)
    base += (usable_pct - 70) * 0.3
    base -= tear * 4
    base -= stain * 3
    base -= contamination * 5
    if qty > 200: base += 4
    elif qty > 100: base += 2
    base += random.gauss(0, 1.5)  # smaller noise than before
    return int(min(100, max(5, base)))


def generate_row():
    fabric    = random.choice(FABRIC_TYPES)
    condition = random.choice(CONDITIONS)
    cond_idx  = CONDITIONS.index(condition)

    tear      = min(5, max(0, cond_idx + random.randint(0, 1)))
    stain     = min(5, max(0, cond_idx + random.randint(0, 1)))
    contam    = min(5, max(0, max(0, cond_idx - 1) + random.randint(0, 1)))
    usable    = round(max(30, min(98, 90 - cond_idx * 15 + random.gauss(0, 3))), 1)
    shrinkage = round(random.uniform(1, 8 + cond_idx * 2), 1)
    qty       = round(random.uniform(10, 600), 1)

    gsm_map = {'cotton':(120,300),'polyester':(80,250),'denim':(280,450),
                'silk':(50,130),'linen':(150,350),'wool':(200,500),
                'nylon':(70,200),'rayon':(80,180),'jute':(200,400),'canvas':(300,600)}
    gsm = random.randint(*gsm_map.get(fabric,(100,300)))

    main_pct  = random.randint(60, 100)
    other_pct = 100 - main_pct
    fiber_ratio = f"{main_pct}% {fabric.capitalize()}" + (f", {other_pct}% Polyester" if other_pct > 0 else "")

    products = RULES[(fabric, condition)]
    score = manufacturability_score(fabric, condition, qty, usable, tear, stain, contam)
    blend = BLEND_RATIOS[condition]

    return {
        'fabric_type':            fabric,
        'fiber_ratio':            fiber_ratio,
        'gsm':                    gsm,
        'weave_type':             random.choice(WEAVE_TYPES),
        'fabric_thickness':       round(random.uniform(0.1, 3.5), 2),
        'stretchability':         random.choice(['low','medium','high']),
        'waste_source':           random.choice(WASTE_SOURCES),
        'waste_form':             random.choice(WASTE_FORMS),
        'quantity_kg':            qty,
        'avg_piece_length_cm':    round(random.uniform(10, 200), 1),
        'avg_piece_width_cm':     round(random.uniform(5, 150), 1),
        'usable_area_percentage': usable,
        'condition':              condition,
        'tear_level':             tear,
        'stain_level':            stain,
        'contamination_level':    contam,
        'shrinkage_percentage':   shrinkage,
        'current_color':          random.choice(['indigo','black','white','olive',
                                                  'red','navy','beige','grey','brown','natural']),
        'color_family':           random.choice(COLOR_FAMILIES),
        'dye_type':               random.choice(DYE_TYPES),
        'color_fastness':         random.randint(1, 5),
        'industry_type':          random.choice(INDUSTRY_TYPES),
        'production_stage':       random.choice(PRODUCTION_STAGES),
        'recommended_product_1':  products[0],
        'recommended_product_2':  products[1],
        'recommended_product_3':  products[2],
        'recommended_product_4':  products[3],
        'recommended_product_5':  products[4],
        'optimal_blend_ratio':    blend,
        'manufacturability_score': score,
    }


def generate_dataset(n=3000, path='ml/textile_waste_dataset.csv'):
    rows = [generate_row() for _ in range(n)]
    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    print(f"✅ Generated {n} rows → {path}")
    print(f"Dataset shape: {df.shape}")
    print(f"\nCondition distribution:\n{df['condition'].value_counts()}")
    print(f"\nFabric distribution:\n{df['fabric_type'].value_counts()}")
    print(f"\nScore range: {df['manufacturability_score'].min()} – {df['manufacturability_score'].max()}")
    return df


if __name__ == '__main__':
    generate_dataset(3000)