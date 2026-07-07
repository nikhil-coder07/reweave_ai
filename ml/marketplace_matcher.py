"""
ReWeave AI — Marketplace Matching Engine
============================================
Local, deterministic buyer-seller matching for textile waste exchange.
No AI/API calls — this is a database scoring problem, solved with a
weighted multi-factor algorithm similar to B2B marketplace matching
engines (Alibaba RFQ matching, ThomasNet supplier matching).

Scoring factors (max 100 points):
  - Material type compatibility   (40 pts)
  - Price compatibility            (25 pts)
  - Quantity fit                   (20 pts)
  - Location proximity             (15 pts)
"""

import re
import math


# ──────────────────────────────────────────────────────────
# MATERIAL TAXONOMY
# Maps raw material text to a normalized category + compatible
# substitute categories (e.g. cotton offcuts can also serve
# buyers looking for "cotton scraps" or "cotton waste")
# ──────────────────────────────────────────────────────────

MATERIAL_TAXONOMY = {
    'cotton':          {'category': 'cotton',     'keywords': ['cotton', 'cotton offcut', 'cotton scrap', 'cotton waste']},
    'polyester':       {'category': 'polyester',   'keywords': ['polyester', 'poly', 'pet']},
    'poly-cotton':     {'category': 'poly_blend',  'keywords': ['poly-cotton', 'polycotton', 'poly cotton', 'blend']},
    'denim':           {'category': 'denim',       'keywords': ['denim', 'jeans', 'indigo']},
    'wool':            {'category': 'wool',        'keywords': ['wool', 'woolen', 'fleece']},
    'silk':            {'category': 'silk',        'keywords': ['silk']},
    'linen':           {'category': 'linen',       'keywords': ['linen', 'flax']},
    'nylon':           {'category': 'nylon',       'keywords': ['nylon']},
    'jute':            {'category': 'jute',        'keywords': ['jute', 'burlap']},
    'viscose':         {'category': 'viscose',     'keywords': ['viscose', 'rayon']},
}

# Categories that can substitute for each other in industrial reuse
# (e.g. a buyer needing "padding material" can use polyester OR poly-blend)
COMPATIBLE_CATEGORIES = {
    'polyester':  ['poly_blend', 'nylon'],
    'poly_blend': ['polyester', 'cotton'],
    'cotton':     ['poly_blend', 'linen'],
    'denim':      ['cotton'],
    'wool':       ['viscose'],
    'silk':       ['viscose'],
}


def normalize_material(text: str) -> str:
    """Map free-text material description to a normalized category."""
    text_lower = text.lower().strip()
    for entry in MATERIAL_TAXONOMY.values():
        for kw in entry['keywords']:
            if kw in text_lower:
                return entry['category']
    return 'other'


# ──────────────────────────────────────────────────────────
# INDIAN TEXTILE HUB GEOGRAPHY
# Used for location proximity scoring — real textile cluster cities
# ──────────────────────────────────────────────────────────

TEXTILE_CLUSTERS = {
    'tamil nadu':  ['coimbatore', 'tirupur', 'erode', 'karur', 'salem', 'chennai', 'madurai'],
    'gujarat':     ['surat', 'ahmedabad', 'rajkot'],
    'maharashtra': ['mumbai', 'pune', 'solapur', 'ichalkaranji'],
    'punjab':      ['ludhiana', 'amritsar'],
    'west bengal': ['kolkata', 'howrah'],
    'rajasthan':   ['jaipur', 'bhilwara', 'pali'],
    'karnataka':   ['bangalore', 'bengaluru', 'hubli'],
}


def location_state(location_text: str) -> str:
    """Extract the state/region from a free-text location string."""
    text_lower = location_text.lower()
    for state, cities in TEXTILE_CLUSTERS.items():
        if state in text_lower:
            return state
        for city in cities:
            if city in text_lower:
                return state
    return 'unknown'


def location_score(seller_location: str, buyer_location: str) -> float:
    """
    Returns 0-15 points based on proximity.
    Same city/cluster = full marks, same state = partial, different = low.
    """
    seller_lower = seller_location.lower()
    buyer_lower  = buyer_location.lower()

    seller_state = location_state(seller_location)
    buyer_state  = location_state(buyer_location)

    # Check for exact city match within the same cluster list
    for state, cities in TEXTILE_CLUSTERS.items():
        seller_city = next((c for c in cities if c in seller_lower), None)
        buyer_city  = next((c for c in cities if c in buyer_lower), None)
        if seller_city and buyer_city and seller_city == buyer_city:
            return 15.0  # same city — ideal, low logistics cost

    if seller_state == buyer_state and seller_state != 'unknown':
        return 11.0  # same state/cluster — good, moderate logistics

    if seller_state != 'unknown' and buyer_state != 'unknown':
        return 4.0  # different states — still possible, higher logistics cost

    return 6.0  # unknown location — neutral, don't penalize too harshly


# ──────────────────────────────────────────────────────────
# SCORING ENGINE
# ──────────────────────────────────────────────────────────

def material_score(seller_material: str, buyer_material: str) -> float:
    """0-40 points based on material compatibility."""
    seller_cat = normalize_material(seller_material)
    buyer_cat  = normalize_material(buyer_material)

    if seller_cat == buyer_cat and seller_cat != 'other':
        return 40.0  # exact category match

    compatible = COMPATIBLE_CATEGORIES.get(seller_cat, [])
    if buyer_cat in compatible:
        return 26.0  # compatible substitute category

    if seller_cat == 'other' or buyer_cat == 'other':
        return 8.0  # unclear match, low confidence

    return 0.0  # incompatible materials


def price_score(seller_price: float, buyer_max_price: float) -> float:
    """
    0-25 points based on price compatibility.
    Full marks if seller's price is at or below buyer's max budget.
    Partial credit with diminishing returns as seller price exceeds budget.
    """
    if buyer_max_price <= 0:
        return 12.5  # no price constraint specified, neutral score

    if seller_price <= buyer_max_price:
        # Reward prices that leave the buyer margin, slight preference for closer-to-budget
        ratio = seller_price / buyer_max_price if buyer_max_price > 0 else 1
        return 25.0 - (abs(1 - ratio) * 5)  # small deduction if price is unusually low (quality concern)

    # Seller price exceeds buyer budget — score drops sharply
    overage_pct = (seller_price - buyer_max_price) / buyer_max_price
    if overage_pct <= 0.1:
        return 15.0  # within 10% over budget, still negotiable
    elif overage_pct <= 0.25:
        return 7.0
    else:
        return 0.0


def quantity_score(seller_qty: float, buyer_min_qty: float, buyer_max_qty: float = None) -> float:
    """
    0-20 points based on whether seller's quantity satisfies buyer's need.
    """
    if buyer_max_qty is None:
        buyer_max_qty = buyer_min_qty * 3  # assume flexible upper bound if not specified

    if seller_qty < buyer_min_qty * 0.5:
        return 2.0  # far too little — minimal viability

    if seller_qty < buyer_min_qty:
        # partial fulfillment still useful for buyer
        fulfillment = seller_qty / buyer_min_qty
        return 8.0 * fulfillment

    if buyer_min_qty <= seller_qty <= buyer_max_qty:
        return 20.0  # perfect fit within buyer's needed range

    # Seller has surplus beyond what buyer needs — still good, slight discount
    return 16.0


def calculate_match_score(listing: dict, demand: dict) -> dict:
    """
    Calculate full weighted match score between a seller listing and buyer demand.

    listing: {'material_type': str, 'price_per_kg': float, 'quantity_kg': float, 'location': str}
    demand:  {'material_needed': str, 'max_price_per_kg': float, 'min_quantity_kg': float,
              'max_quantity_kg': float, 'location': str, 'buyer_name': str}
    """
    m_score = material_score(listing['material_type'], demand['material_needed'])

    # Skip further scoring if materials are fundamentally incompatible
    if m_score == 0.0:
        return {'total_score': 0.0, 'breakdown': {'material': 0, 'price': 0, 'quantity': 0, 'location': 0}}

    p_score = price_score(listing['price_per_kg'], demand.get('max_price_per_kg', 0))
    q_score = quantity_score(
        listing['quantity_kg'],
        demand.get('min_quantity_kg', 0),
        demand.get('max_quantity_kg')
    )
    l_score = location_score(listing['location'], demand.get('location', ''))

    total = round(m_score + p_score + q_score + l_score, 1)

    return {
        'total_score': total,
        'match_pct': f"{int(total)}%",
        'breakdown': {
            'material': round(m_score, 1),
            'price':    round(p_score, 1),
            'quantity': round(q_score, 1),
            'location': round(l_score, 1),
        }
    }


def find_matches(listing: dict, demand_pool: list, top_n: int = 5) -> list:
    """
    Score a new listing against a pool of buyer demands, return top N ranked matches.

    listing: dict with material_type, price_per_kg, quantity_kg, location
    demand_pool: list of demand dicts (from BuyerDemand DB table)
    """
    scored = []
    for demand in demand_pool:
        result = calculate_match_score(listing, demand)
        if result['total_score'] > 15:  # filter out near-zero matches
            scored.append({
                'buyer':        demand.get('buyer_name', 'Unknown Factory'),
                'location':     demand.get('location', ''),
                'need':         demand.get('material_needed', ''),
                'match_pct':    result['match_pct'],
                'score':        result['total_score'],
                'offer_price':  f"₹{demand.get('max_price_per_kg', 0)}/kg budget",
                'breakdown':    result['breakdown'],
            })

    scored.sort(key=lambda x: x['score'], reverse=True)
    return scored[:top_n]


def generate_tip(matches: list, listing: dict) -> str:
    """Generate a practical recommendation based on match results."""
    if not matches:
        return ("No strong buyer matches found right now for this material/price combination. "
                "Consider adjusting your price or broadening the material description — "
                "new buyer demand is added regularly.")

    best = matches[0]
    if best['score'] >= 85:
        return (f"Strong match with {best['buyer']} ({best['match_pct']} compatibility). "
                f"This is a high-confidence pairing — consider reaching out directly.")
    elif best['score'] >= 60:
        return (f"Decent match with {best['buyer']} ({best['match_pct']}). "
                f"Price or quantity may need slight negotiation to finalize.")
    else:
        return (f"Found {len(matches)} potential match(es), but compatibility is moderate. "
                f"Consider adjusting your listing details for stronger matches.")