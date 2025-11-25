"""
─────────────────────────────────────────────────────────────────────────────
HINWEIS: Diese Datei wurde mit Unterstützung von KI-Tools erstellt.

Verwendeter Prompt (Oktober 2025):
"Schreibe eine zentrale Szenario-Fabrik für A–H mit einheitlicher API
get_scenario(name, seed) und list_scenarios()."

KI-Modell: Claude Sonnet 4.5 (Anthropic)
Manuelle Review: Szenarionamen, Rückgabewerte und Fehlerfälle geprüft
─────────────────────────────────────────────────────────────────────────────

Scenario utilities: Central factory for creating scenarios by name.

Provides unified interface for all scenario types (A-H).
"""

from engstellensim.env.scenario import (
    create_realistic_scenario,
    create_scenario_b,
    create_scenario_c,
    create_scenario_d,
    create_scenario_e,
    create_scenario_f,
    create_scenario_g,
    create_scenario_h,
    Scenario,
)


def get_scenario(scenario_name: str = "A", seed: int = 42) -> Scenario:
    """
    Get a scenario by name.
    
    Args:
        scenario_name: 'A', 'B', 'C', 'D', 'E', 'F', 'G', or 'H'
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
    elif scenario_name == "E":
        return create_scenario_e(num_trains=30, bottleneck_travel_time=2, seed=seed)
    elif scenario_name == "F":
        return create_scenario_f(num_trains=25, bottleneck_travel_time=2, seed=seed)
    elif scenario_name == "G":
        return create_scenario_g(num_trains=20, bottleneck_travel_time=2, seed=seed)
    elif scenario_name == "H":
        return create_scenario_h(num_trains=15, seed=seed)
    else:
        raise ValueError(f"Invalid scenario: {scenario_name}. Must be A-H.")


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
        "E": "Peak Hour (30 trains, dense Poisson, bimodal deadlines)",
        "F": "Priorities (60% high-priority, 40% low-priority groups)",
        "G": "Bursty Traffic (3 bursts with gaps, wave patterns)",
        "H": "Variable Speed (Robustness test, travel_time variation)",
    }

