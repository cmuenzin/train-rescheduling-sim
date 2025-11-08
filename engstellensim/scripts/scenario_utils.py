"""
Scenario utilities: Central factory for creating scenarios by name.

Provides unified interface for all scenario types (A-D).
"""

from engstellensim.env.scenario import (
    create_realistic_scenario,
    create_scenario_b,
    create_scenario_c,
    create_scenario_d,
    Scenario,
)


def get_scenario(scenario_name: str = "A", seed: int = 42) -> Scenario:
    """
    Get a scenario by name.
    
    Args:
        scenario_name: 'A', 'B', 'C', or 'D'
        seed: Random seed for reproducibility
    
    Returns:
        Scenario object
    
    Raises:
        ValueError: If scenario_name is invalid
    """
    scenario_name = scenario_name.upper()
    
    if scenario_name == "A":
        return create_realistic_scenario(num_trains=15, bottleneck_travel_time=2, seed=seed)
    elif scenario_name == "B":
        return create_scenario_b(num_trains=15, bottleneck_travel_time=2, seed=seed)
    elif scenario_name == "C":
        return create_scenario_c(num_trains=20, bottleneck_travel_time=2, seed=seed)
    elif scenario_name == "D":
        return create_scenario_d(num_trains=20, bottleneck_travel_time=2, seed=seed)
    else:
        raise ValueError(f"Invalid scenario: {scenario_name}. Must be A, B, C, or D.")


def list_scenarios() -> dict:
    """
    List all available scenarios with descriptions.
    
    Returns:
        Dict mapping scenario names to descriptions
    """
    return {
        "A": "Baseline (Uniform deadlines, deterministic arrivals)",
        "B": "Mixed Deadlines (Tight/Loose mix)",
        "C": "Poisson Arrivals (Variable train count)",
        "D": "Complex Mix (Poisson arrivals + Mixed deadlines)",
    }
