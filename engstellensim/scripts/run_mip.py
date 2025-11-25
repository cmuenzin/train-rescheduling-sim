"""
─────────────────────────────────────────────────────────────────────────────
HINWEIS: Diese Datei wurde mit Unterstützung von KI-Tools erstellt.

Verwendeter Prompt (Oktober 2025):
"Vergleiche FCFS, EDD und MIP (Receding Horizon) für Szenario A–D,
drucke KPIs und eine kompakte Vergleichstabelle. CLI: optionaler
Szenario-Parameter (Standard A)."

KI-Modell: Claude Sonnet 4.5 (Anthropic)
Manuelle Review: Szenario-Ladung, MIP-Aufruf und KPI-Ausgabe geprüft
─────────────────────────────────────────────────────────────────────────────

Run MIP dispatcher comparison against greedy strategies.

Compares: FCFS vs EDD vs MIP (Receding Horizon k=10)

Usage:
    python run_mip.py           # Default: Scenario A
    python run_mip.py A         # Explicit Scenario A
    python run_mip.py B         # Scenario B (Mixed Deadlines)
    python run_mip.py C         # Scenario C (Poisson Arrivals)
    python run_mip.py D         # Scenario D (Complex Mix)
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from engstellensim.env.core_env import BottleneckEnv
from engstellensim.dispatchers.greedy import GreedyDispatcher
from engstellensim.dispatchers.mip_dispatcher import MIPDispatcher
from scenario_utils import get_scenario, list_scenarios


def main():
    """Main entry point."""
    # Parse scenario argument
    scenario_name = sys.argv[1].upper() if len(sys.argv) > 1 else "A"
    
    if scenario_name not in ["A", "B", "C", "D"]:
        print(f"Invalid scenario: {scenario_name}")
        print(f"Available scenarios:")
        for name, desc in list_scenarios().items():
            print(f"  {name}: {desc}")
        sys.exit(1)
    
    print("=" * 70)
    print(f"Dispatching Strategy Comparison - Scenario {scenario_name}")
    print("=" * 70)

    # Create scenario
    scenario = get_scenario(scenario_name, seed=42)

    print(f"\nScenario {scenario_name}: {list_scenarios()[scenario_name]}")
    print(f"  - Trains: {len(scenario.trains)}")
    print(f"  - Time horizon: {scenario.time_horizon} steps")
    print(f"  - Bottlenecks: {len(scenario.bottlenecks)}")

    # Run FCFS
    print("\n" + "=" * 70)
    print("FCFS Strategy (First-Come-First-Served)")
    print("=" * 70)
    env_fcfs = BottleneckEnv(scenario)
    dispatcher_fcfs = GreedyDispatcher(env_fcfs, strategy="fcfs")
    stats_fcfs = dispatcher_fcfs.run_episode()
    print_stats(stats_fcfs)

    # Run EDD
    print("\n" + "=" * 70)
    print("EDD Strategy (Earliest Due Date)")
    print("=" * 70)
    env_edd = BottleneckEnv(scenario)
    dispatcher_edd = GreedyDispatcher(env_edd, strategy="edd")
    stats_edd = dispatcher_edd.run_episode()
    print_stats(stats_edd)

    # Run MIP
    print("\n" + "=" * 70)
    print("MIP Strategy (Receding Horizon k=10)")
    print("=" * 70)
    try:
        env_mip = BottleneckEnv(scenario)
        dispatcher_mip = MIPDispatcher(env_mip, horizon_k=10)
        stats_mip = dispatcher_mip.run_episode()
        print_stats(stats_mip)
    except ImportError as e:
        print(f"ERROR: {e}")
        print("Skipping MIP comparison")
        stats_mip = None

    # Comparison
    print("\n" + "=" * 70)
    print("Comparison")
    print("=" * 70)
    print(f"Strategy         | Avg Delay | P95 Delay | Max Delay | Completed | Throughput")
    print("-" * 90)
    print(
        f"FCFS             | {stats_fcfs['avg_delay']:9.2f} | "
        f"{stats_fcfs['p95_delay']:9.2f} | {stats_fcfs['max_delay']:9.2f} | "
        f"{stats_fcfs['completed_trains']:9d} | {stats_fcfs['throughput']:10.4f}"
    )
    print(
        f"EDD              | {stats_edd['avg_delay']:9.2f} | "
        f"{stats_edd['p95_delay']:9.2f} | {stats_edd['max_delay']:9.2f} | "
        f"{stats_edd['completed_trains']:9d} | {stats_edd['throughput']:10.4f}"
    )
    if stats_mip:
        print(
            f"MIP (k=10)       | {stats_mip['avg_delay']:9.2f} | "
            f"{stats_mip['p95_delay']:9.2f} | {stats_mip['max_delay']:9.2f} | "
            f"{stats_mip['completed_trains']:9d} | {stats_mip['throughput']:10.4f}"
        )
        
        # MIP comparison
        mip_vs_edd = ((stats_edd['avg_delay'] - stats_mip['avg_delay']) / stats_edd['avg_delay']) * 100
        print(f"\n✓ MIP vs EDD: {mip_vs_edd:+.1f}%")


def print_stats(stats: dict):
    """Pretty print statistics dict."""
    print(f"\n  Strategy:       {stats.get('strategy', 'N/A')}")
    print(f"  Total trains:   {stats['total_trains']}")
    print(f"  Completed:      {stats['completed_trains']}")
    print(f"  Avg delay:      {stats['avg_delay']:.2f} time steps")
    print(f"  P95 delay:      {stats['p95_delay']:.2f} time steps")
    print(f"  Max delay:      {stats['max_delay']:.2f} time steps")
    print(f"  Throughput:     {stats['throughput']:.4f} trains/step")
    print(f"  Final time:     {stats['final_time']} steps")


if __name__ == "__main__":
    main()
