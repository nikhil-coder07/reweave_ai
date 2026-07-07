"""
ReWeave AI — Dye Formula Optimizer
=====================================
Local rules-based dye formulation engine based on real textile dye
chemistry: dye class selection by fiber type, color mixing theory
(RYB/CMY blending), and standard industry water/temperature/time
parameters per dye class.

No ML training required for the core formula — dye chemistry follows
well-documented deterministic rules.
"""


FIBER_DYE_MAP = {
    '100% cotton':            {'dye_class': 'Reactive',  'fixation_temp_c': 60,  'liquor_ratio': 8},
    'polyester-cotton blend': {'dye_class': 'Disperse + Reactive', 'fixation_temp_c': 130, 'liquor_ratio': 10},
    'recycled polyester':     {'dye_class': 'Disperse',  'fixation_temp_c': 130, 'liquor_ratio': 10},
    'linen':                  {'dye_class': 'Reactive',  'fixation_temp_c': 60,  'liquor_ratio': 10},
    'wool':                   {'dye_class': 'Acid',      'fixation_temp_c': 98,  'liquor_ratio': 15},
    'silk':                   {'dye_class': 'Acid',      'fixation_temp_c': 85,  'liquor_ratio': 20},
    'nylon':                  {'dye_class': 'Acid',      'fixation_temp_c': 95,  'liquor_ratio': 15},
    'denim':                  {'dye_class': 'Vat (Indigo)', 'fixation_temp_c': 25, 'liquor_ratio': 6},
}

DYE_PRIMARIES = {
    'red':    {'hex': '#c0392b', 'dye_name': 'Reactive Red'},
    'blue':   {'hex': '#2980b9', 'dye_name': 'Reactive Blue'},
    'yellow': {'hex': '#f1c40f', 'dye_name': 'Reactive Yellow'},
    'black':  {'hex': '#1a1a1a', 'dye_name': 'Reactive Black'},
    'orange': {'hex': '#e67e22', 'dye_name': 'Reactive Orange'},
    'green':  {'hex': '#27ae60', 'dye_name': 'Reactive Green'},
    'purple': {'hex': '#8e44ad', 'dye_name': 'Reactive Violet'},
    'brown':  {'hex': '#8b5a2b', 'dye_name': 'Reactive Brown'},
}

COLOR_KEYWORDS = {
    'indigo': 'blue', 'navy': 'blue', 'sky': 'blue', 'teal': 'blue',
    'forest': 'green', 'olive': 'green', 'lime': 'green', 'mint': 'green',
    'crimson': 'red', 'maroon': 'red', 'cherry': 'red', 'rose': 'red',
    'amber': 'orange', 'rust': 'orange', 'tan': 'orange', 'peach': 'orange',
    'gold': 'yellow', 'mustard': 'yellow', 'lemon': 'yellow', 'cream': 'yellow',
    'violet': 'purple', 'lavender': 'purple', 'plum': 'purple', 'magenta': 'purple',
    'beige': 'brown', 'khaki': 'brown', 'coffee': 'brown', 'chocolate': 'brown',
    'charcoal': 'black', 'ebony': 'black', 'jet': 'black',
    'white': 'yellow',
}


def detect_color_family(color_name: str) -> str:
    name = color_name.lower().strip()
    if name in DYE_PRIMARIES:
        return name
    for keyword, family in COLOR_KEYWORDS.items():
        if keyword in name:
            return family
    for primary in DYE_PRIMARIES:
        if primary in name:
            return primary
    return 'blue'


def get_fiber_profile(fiber_type: str) -> dict:
    key = fiber_type.lower().strip()
    for k, v in FIBER_DYE_MAP.items():
        if k in key or key in k:
            return {**v, 'matched_key': k}
    if 'cotton' in key:
        return {**FIBER_DYE_MAP['100% cotton'], 'matched_key': '100% cotton'}
    if 'poly' in key:
        return {**FIBER_DYE_MAP['recycled polyester'], 'matched_key': 'recycled polyester'}
    if 'wool' in key:
        return {**FIBER_DYE_MAP['wool'], 'matched_key': 'wool'}
    if 'silk' in key:
        return {**FIBER_DYE_MAP['silk'], 'matched_key': 'silk'}
    return {**FIBER_DYE_MAP['100% cotton'], 'matched_key': '100% cotton'}


def color_mix_ratio(current_family: str, target_family: str) -> list:
    wheel = ['red', 'orange', 'yellow', 'green', 'blue', 'purple']

    if current_family == target_family:
        return [
            {'dye': DYE_PRIMARIES[target_family]['dye_name'], 'pct': 100,
             'purpose': 'Refresh and reinforce existing shade'}
        ]

    if current_family not in wheel or target_family not in wheel:
        return [
            {'dye': DYE_PRIMARIES[target_family]['dye_name'], 'pct': 85,
             'purpose': f'Primary overdye to achieve {target_family}'},
            {'dye': 'Color Stripping Agent', 'pct': 15,
             'purpose': 'Pre-treatment to neutralize existing dye before overdyeing'},
        ]

    idx_current = wheel.index(current_family)
    idx_target = wheel.index(target_family)
    distance = min(abs(idx_current - idx_target), len(wheel) - abs(idx_current - idx_target))

    if distance == 1:
        return [
            {'dye': DYE_PRIMARIES[target_family]['dye_name'], 'pct': 70,
             'purpose': 'Primary shade shift'},
            {'dye': DYE_PRIMARIES[current_family]['dye_name'], 'pct': 30,
             'purpose': 'Undertone blending for smooth transition'},
        ]
    elif distance == 2:
        return [
            {'dye': DYE_PRIMARIES[target_family]['dye_name'], 'pct': 80,
             'purpose': 'Primary overdye'},
            {'dye': 'Neutralizing Agent', 'pct': 20,
             'purpose': 'Cancel residual undertone before redye'},
        ]
    else:
        return [
            {'dye': 'Color Stripping Agent', 'pct': 25,
             'purpose': 'Strip existing deep color before redye'},
            {'dye': DYE_PRIMARIES[target_family]['dye_name'], 'pct': 75,
             'purpose': 'Full strength overdye for opposite-wheel color change'},
        ]


def calculate_savings(distance_level: int, batch_weight_kg: float) -> dict:
    base_water_per_kg = 35
    saved_trials = 2
    water_saved = int(batch_weight_kg * base_water_per_kg * saved_trials * 0.4)
    chemical_pct = 30 + (distance_level * 8)
    return {
        'water_saved': f"{water_saved} litres",
        'chemical_saved': f"{min(chemical_pct, 55)}%",
    }


def optimize_dye(current_color, target_color, fiber_type, batch_weight_kg):
    current_family = detect_color_family(current_color)
    target_family = detect_color_family(target_color)
    fiber_profile = get_fiber_profile(fiber_type)

    formula = color_mix_ratio(current_family, target_family)

    wheel = ['red', 'orange', 'yellow', 'green', 'blue', 'purple']
    if current_family in wheel and target_family in wheel:
        idx_c, idx_t = wheel.index(current_family), wheel.index(target_family)
        distance = min(abs(idx_c - idx_t), len(wheel) - abs(idx_c - idx_t))
    else:
        distance = 3

    savings = calculate_savings(distance, float(batch_weight_kg))

    liquor_ratio = fiber_profile['liquor_ratio']
    water_volume = int(float(batch_weight_kg) * liquor_ratio)

    return {
        'formula': [{'dye': f['dye'], 'amount': f"{f['pct']}%", 'purpose': f['purpose']} for f in formula],
        'dye_class': fiber_profile['dye_class'],
        'water': f"{water_volume} litres",
        'temp': f"{fiber_profile['fixation_temp_c']}°C",
        'time': '45-60 min' if distance <= 1 else '60-90 min',
        'liquor_ratio': f"1:{liquor_ratio}",
        'chemical_saved': savings['chemical_saved'],
        'water_saved': savings['water_saved'],
        'matched_fiber': fiber_profile['matched_key'],
        'color_shift_distance': distance,
    }
