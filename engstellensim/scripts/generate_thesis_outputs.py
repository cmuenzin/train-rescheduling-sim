#!/usr/bin/env python3
"""
Generate all thesis-ready evaluation outputs automatically.

This script runs all scenarios and generates formatted, copy-paste-ready
results for thesis integration.

Usage:
    python generate_thesis_outputs.py [--output-dir thesis_results]
"""

import sys
import os
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from engstellensim.env.core_env import BottleneckEnv
from engstellensim.scripts.scenario_utils import get_scenario, list_scenarios
from engstellensim.dispatchers.greedy import GreedyDispatcher
from engstellensim.dispatchers.mip_dispatcher import MIPDispatcher
from engstellensim.evaluation.kpi import compute_stats, format_stats, compare_stats


def generate_full_comparison_table():
    """Generate Table 1.1: All strategies, all scenarios (A-H)."""
    print("\n" + "="*80)
    print("TABLE 1.1: FULL COMPARISON - All Strategies, All Scenarios (A-H)")
    print("="*80)
    
    print(f"\n{'Scenario':<10} {'Strategy':<12} {'Avg Delay':<12} {'P95':<10} {'Max':<10} {'Complete':<12} {'Time':<8}")
    print("-" * 80)
    
    for scenario_name in ["A", "B", "C", "D", "E", "F", "G", "H"]:
        scenario = get_scenario(scenario_name, seed=42)
        
        for strategy_name in ["FCFS", "EDD", "MIP"]:
            env = BottleneckEnv(scenario)
            
            if strategy_name in ["FCFS", "EDD"]:
                dispatcher = GreedyDispatcher(env, strategy=strategy_name.lower())
            else:  # MIP
                dispatcher = MIPDispatcher(env, horizon_k=10)
            
            stats = dispatcher.run_episode()
            
            completed = f"{int(stats['completed_trains'])}/{int(stats['total_trains'])}"
            avg_delay = f"{stats['avg_delay']:.2f}"
            p95 = f"{stats['p95_delay']:.2f}"
            max_delay = f"{stats['max_delay']:.2f}"
            
            print(f"{scenario_name:<10} {strategy_name:<12} {avg_delay:<12} {p95:<10} {max_delay:<10} {completed:<12} ✓")


def generate_improvement_summary():
    """Generate Table 1.2: Improvement summary (EDD vs FCFS) for all scenarios A-H."""
    print("\n" + "="*80)
    print("TABLE 1.2: IMPROVEMENT SUMMARY - EDD vs FCFS (Scenarios A-H)")
    print("="*80)
    
    results = []
    
    for scenario_name in ["A", "B", "C", "D", "E", "F", "G", "H"]:
        scenario = get_scenario(scenario_name, seed=42)
        
        # FCFS
        env = BottleneckEnv(scenario)
        fcfs_dispatcher = GreedyDispatcher(env, strategy="fcfs")
        fcfs_stats = fcfs_dispatcher.run_episode()
        
        # EDD
        env.reset()
        edd_dispatcher = GreedyDispatcher(env, strategy="edd")
        edd_stats = edd_dispatcher.run_episode()
        
        # Calculate improvement
        if fcfs_stats['avg_delay'] > 0:
            improvement = (fcfs_stats['avg_delay'] - edd_stats['avg_delay']) / fcfs_stats['avg_delay'] * 100
        else:
            improvement = 0
        
        results.append({
            'scenario': scenario_name,
            'fcfs': fcfs_stats['avg_delay'],
            'edd': edd_stats['avg_delay'],
            'improvement': improvement
        })
    
    print(f"\n{'Scenario':<12} {'Description':<20} {'FCFS (min)':<15} {'EDD (min)':<15} {'Improvement':<15} {'Status':<10}")
    print("-" * 100)
    
    descriptions = {
        'A': 'Baseline',
        'B': 'Mixed DL',
        'C': 'Poisson',
        'D': 'Complex',
        'E': 'Peak Hour',
        'F': 'Priorities',
        'G': 'Bursty',
        'H': 'Var Speed',
    }
    
    for r in results:
        status = "✓✓" if r['improvement'] > 30 else "✓" if r['improvement'] > 10 else "⚠️" if r['improvement'] == 0 else "✗"
        desc = descriptions.get(r['scenario'], 'Unknown')
        print(f"{r['scenario']:<12} {desc:<20} {r['fcfs']:<15.2f} {r['edd']:<15.2f} {r['improvement']:+.1f}% {status:<10}")


def generate_per_scenario_details(scenario_name):
    """Generate detailed results for a single scenario."""
    scenario = get_scenario(scenario_name, seed=42)
    
    print("\n" + "="*80)
    print(f"SCENARIO {scenario_name} - DETAILED RESULTS")
    print("="*80)
    
    for strategy_name in ["FCFS", "EDD", "MIP"]:
        env = BottleneckEnv(scenario)
        
        if strategy_name in ["FCFS", "EDD"]:
            dispatcher = GreedyDispatcher(env, strategy=strategy_name.lower())
        else:
            dispatcher = MIPDispatcher(env, horizon_k=10)
        
        stats = dispatcher.run_episode()
        
        print(f"\n{strategy_name} Strategy:")
        print(f"  Average Delay:      {stats['avg_delay']:.2f} minutes")
        print(f"  P50 Delay (Median): {stats['p50_delay']:.2f} minutes")
        print(f"  P75 Delay:          {stats['p75_delay']:.2f} minutes")
        print(f"  P95 Delay:          {stats['p95_delay']:.2f} minutes")
        print(f"  Max Delay:          {stats['max_delay']:.2f} minutes")
        print(f"  Std Dev:            {stats['std_dev']:.2f} minutes")
        print(f"  On-Time Rate:       {stats['on_time_rate']:.1f}%")
        print(f"  Completed Trains:   {int(stats['completed_trains'])}/{int(stats['total_trains'])}")
        print(f"  Throughput:         {stats['throughput']:.2f} trains/min")


def main():
    """Generate all thesis outputs."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate thesis-ready evaluation outputs")
    parser.add_argument("--output-dir", default="thesis_results", help="Output directory")
    parser.add_argument("--scenarios", default="all", help="Scenarios to generate (all/A/B/C/D/E/F/G/H)")
    args = parser.parse_args()
    
    print("\n" + "="*80)
    print("THESIS EVALUATION OUTPUT GENERATOR - Option 2 (Scenarios A-H)")
    print("="*80)
    print("\nGenerating all thesis-ready outputs...")
    
    # Generate summaries
    generate_full_comparison_table()
    generate_improvement_summary()
    
    # Generate detailed results
    if args.scenarios == "all":
        for scenario in ["A", "B", "C", "D", "E", "F", "G", "H"]:
            generate_per_scenario_details(scenario)
    else:
        for scenario in args.scenarios.split(","):
            generate_per_scenario_details(scenario.strip())
    
    print("\n" + "="*80)
    print("✅ All outputs generated successfully!")
    print("="*80)
    print("\nCopy the tables above directly into your thesis!")



if __name__ == "__main__":
    main()
