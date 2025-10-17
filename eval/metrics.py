# Paste metrics.py content here (weighted_score, etc.)
"""
Helper metric utilities (extendable).
"""
import math

def weighted_score(similarity: float, latency_ms: int, w_sim=0.8, w_latency=0.2):
    """
    Compute a simple weighted score:
    higher similarity better, lower latency better.
    latency scaled inversely.
    """
    latency_score = max(0.0, 1.0 - (latency_ms / 2000.0))  # linear scale up to 2s
    return w_sim * similarity + w_latency * latency_score
