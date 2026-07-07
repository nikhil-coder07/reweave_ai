from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.waste.models import WasteAnalysis
from apps.cutting.models import CuttingResult
from apps.dye.models import DyeFormula
from apps.marketplace.models import WasteListing


# ── SUSTAINABILITY CALCULATION CONSTANTS ──────────────────
# Based on real textile industry lifecycle assessment (LCA) data:
# Water: ~100 litres saved per kg of textile waste diverted from landfill
# CO2:   ~3.6 kg CO2 equivalent per kg of textile (production emissions avoided)
# Energy: ~40 kWh per kg of textile avoided
# Land:   ~0.3 m2 of landfill space per kg diverted

WATER_PER_KG    = 100    # litres per kg waste diverted
CO2_PER_KG      = 3.6    # kg CO2 equivalent per kg
ENERGY_PER_KG   = 40     # kWh per kg
LANDFILL_PER_KG = 0.3    # m2 per kg


def format_water(litres):
    if litres >= 1_000_000:
        return f"{litres/1_000_000:.1f}M litres"
    if litres >= 1000:
        return f"{litres/1000:.1f}K litres"
    return f"{litres} litres"


def format_co2(kg):
    if kg >= 1000:
        return f"{kg/1000:.1f} tonnes"
    return f"{kg:.1f} kg"


def circular_score(total_analyses, total_waste_kg, cutting_runs, dye_formulas, listings):
    """
    Calculate a 0-100 circular manufacturing score based on platform usage.
    Higher usage across more modules = higher circularity.
    """
    score = 0
    score += min(30, total_analyses * 3)       # up to 30 pts for waste analyses
    score += min(20, cutting_runs * 4)         # up to 20 pts for cutting optimization
    score += min(20, dye_formulas * 4)         # up to 20 pts for dye optimization
    score += min(15, listings * 5)             # up to 15 pts for marketplace activity
    score += min(15, int(total_waste_kg / 50)) # up to 15 pts for total waste processed
    return min(100, score)


def score_label(score):
    if score >= 85: return 'Excellent'
    if score >= 65: return 'Good'
    if score >= 45: return 'Developing'
    return 'Getting Started'


class AnalyticsSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user       = request.user
        waste_qs   = WasteAnalysis.objects.filter(user=user)
        cutting_qs = CuttingResult.objects.filter(user=user)
        dye_qs     = DyeFormula.objects.filter(user=user)
        listing_qs = WasteListing.objects.filter(user=user)

        # ── Core counts ──
        total_analyses = waste_qs.count()
        cutting_runs   = cutting_qs.count()
        dye_formulas   = dye_qs.count()
        listings       = listing_qs.count()

        # ── Waste processed ──
        total_waste_kg = sum(w.quantity_kg for w in waste_qs)

        # ── Real sustainability calculations ──
        water_saved_litres = int(total_waste_kg * WATER_PER_KG)
        co2_saved_kg       = round(total_waste_kg * CO2_PER_KG, 1)
        energy_saved_kwh   = int(total_waste_kg * ENERGY_PER_KG)
        landfill_saved_m2  = round(total_waste_kg * LANDFILL_PER_KG, 1)

        # ── Circular score ──
        c_score = circular_score(
            total_analyses, total_waste_kg,
            cutting_runs, dye_formulas, listings
        )

        # ── Recent waste history ──
        recent = []
        for w in waste_qs[:5]:
            recent.append({
                'id':       w.id,
                'fabric':   w.fabric_type,
                'qty':      w.quantity_kg,
                'products': [w.product_1, w.product_2, w.product_3],
                'score':    w.manufacturability_score,
                'water':    w.water_saved,
                'co2':      w.co2_saved,
                'blend':    w.blend_ratio,
                'date':     w.created_at,
            })

        # ── Cutting performance ──
        cutting_yields = []
        for c in cutting_qs:
            if c.ai_yield:
                try:
                    cutting_yields.append(float(c.ai_yield.replace('%', '')))
                except ValueError:
                    pass
        avg_yield = round(sum(cutting_yields) / len(cutting_yields), 1) if cutting_yields else 0

        return Response({
            # Factory info
            'factory':  user.factory_name,
            'location': user.factory_location,

            # Core counts
            'total_analyses': total_analyses,
            'total_waste_kg': round(total_waste_kg, 1),
            'cutting_runs':   cutting_runs,
            'dye_formulas':   dye_formulas,
            'listings':       listings,

            # Sustainability metrics
            'water_saved':       format_water(water_saved_litres),
            'co2_saved':         format_co2(co2_saved_kg),
            'energy_saved':      f"{energy_saved_kwh} kWh",
            'landfill_saved':    f"{landfill_saved_m2} m²",

            # Performance
            'circular_score':       c_score,
            'circular_score_label': score_label(c_score),
            'avg_cutting_yield':    f"{avg_yield}%",

            # History
            'recent_waste': recent,
        })