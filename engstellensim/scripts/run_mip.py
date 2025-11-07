"""
Run MIP dispatcher comparison against greedy strategies.

Compares: FCFS vs EDD vs MIP (Receding Horizon k=5)
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from engstellensim.env.scenario import create_realistic_scenario
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.dispatchers.greedy import GreedyDispatcher
from engstellensim.dispatchers.mip_dispatcher import MIPDispatcher


def main():
    """Main entry point."""
    print("=" * 70)
    print("Dispatching Strategy Comparison: Greedy vs MIP")
    print("=" * 70)

    # Create scenario
    scenario = create_realistic_scenario(num_trains=15, bottleneck_travel_time=2, seed=42)

    print(f"\nScenario: {len(scenario.trains)} trains")
    print(f"  - Time horizon: {scenario.time_horizon} steps")
    print(f"  - Bottlenecks: {len(scenario.bottlenecks)}")
    print(f"  - Bottleneck Travel Time: {scenario.bottlenecks[0].travel_time} steps")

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
