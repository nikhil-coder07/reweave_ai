
import sys
import os
 
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
 
from ml.cutting_optimizer import optimize_cutting as _optimize_cutting
 
 
def optimize_cutting(length_cm, width_cm, pattern_type, goal):
    """
    Calls the local geometric optimization algorithm.
    No ML training, no API call — pure deterministic packing.
    """
    return _optimize_cutting(length_cm, width_cm, pattern_type, goal)
 