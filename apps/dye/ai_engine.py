import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from ml.dye_optimizer import optimize_dye as _optimize_dye


def optimize_dye(current_color, target_color, fiber_type, batch_weight_kg):
    """
    Calls the local dye chemistry rules engine.
    No API call, no ML training — deterministic textile dye science.
    """
    return _optimize_dye(current_color, target_color, fiber_type, batch_weight_kg)
