import sys
import os

# Add project root to path so we can import ml/
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from ml.predictor import predict


def analyze_waste(**kwargs) -> dict:
    """
    Calls the local ML model instead of Anthropic API.
    Accepts all waste parameters as kwargs.
    """
    return predict(kwargs)