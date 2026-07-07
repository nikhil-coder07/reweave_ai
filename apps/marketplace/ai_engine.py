import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from ml.marketplace_matcher import find_matches as _find_matches, generate_tip as _generate_tip


def find_matches(listing: dict, demand_pool: list, top_n: int = 5) -> dict:
    """
    Calls the local weighted-scoring matching algorithm.
    No API call — deterministic multi-factor B2B matching logic.
    """
    matches = _find_matches(listing, demand_pool, top_n=top_n)
    tip = _generate_tip(matches, listing)
    return {
        'matches': matches,
        'tip': tip,
    }