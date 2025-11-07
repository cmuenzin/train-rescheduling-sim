"""
Example script: run greedy dispatchers on a scenario and print KPIs.

Usage:
    python -m engstellensim.scripts.run_greedy
"""

import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from engstellensim.env.scenario import create_simple_scenario, create_realistic_scenario
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.dispatchers.greedy import GreedyDispatcher


def main():
    """Main entry point."""
    print("=" * 70)
    print("Greedy Dispatching Simulation")
    print("=" * 70)

    # Create scenario (realistic: with congestion from station backpressure)
    scenario = create_realistic_scenario(
        num_trains=15, 
        bottleneck_travel_time=2,
        station_capacity=3,  # Small station to cause backpressure into engstelle!
        seed=42
    )
    print(f"\nScenario: {len(scenario.trains)} trains")
    print(f"  - Time horizon: {scenario.time_horizon} steps")
    print(f"  - Bottlenecks: {len(scenario.bottlenecks)}")
    print(f"    * BN0 (Engstelle): Cap={scenario.bottlenecks[0].capacity}, Travel={scenario.bottlenecks[0].travel_time}")
    print(f"    * BN1 (Bahnhof): Cap={scenario.bottlenecks[1].capacity} ← Limited capacity causes backpressure")
    print(f"  - Links: {len(scenario.links)}")
    print(f"  - Dispatcher acts on: BN0 (Engstelle) only")


    # Run FCFS strategy
    print("\n" + "=" * 70)
    print("FCFS Strategy (First-Come-First-Served)")
    print("=" * 70)
    env_fcfs = BottleneckEnv(scenario)
    dispatcher_fcfs = GreedyDispatcher(env_fcfs, strategy="fcfs")
    stats_fcfs = dispatcher_fcfs.run_episode()
    print_stats(stats_fcfs)

    # Run EDD strategy
    print("\n" + "=" * 70)
    print("EDD Strategy (Earliest Due Date)")
    print("=" * 70)
    env_edd = BottleneckEnv(scenario)
    dispatcher_edd = GreedyDispatcher(env_edd, strategy="edd")
    stats_edd = dispatcher_edd.run_episode()
    print_stats(stats_edd)

    # Compare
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
