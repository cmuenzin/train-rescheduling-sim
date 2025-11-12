"""
KPI calculation and evaluation metrics.

Computes performance indicators from simulation results.
"""

from typing import Dict, List, Any


def compute_kpis(completion_stats: Dict[str, Any]) -> Dict[str, float]:
    """
    Compute KPIs from environment completion stats.

    Args:
        completion_stats: dict from env.get_completion_stats()

    Returns:
        Dictionary of KPIs with meaningful names
    """
    return {
        "avg_delay": completion_stats.get("avg_delay", 0.0),
        "p95_delay": completion_stats.get("p95_delay", 0.0),
        "max_delay": completion_stats.get("max_delay", 0.0),
        "throughput": completion_stats.get("throughput", 0.0),
        "utilization": completion_stats.get("utilization", 0.0),
        "completion_rate": completion_stats.get("completed_trains", 0) / max(
            completion_stats.get("total_trains", 1), 1
        ),
    }
