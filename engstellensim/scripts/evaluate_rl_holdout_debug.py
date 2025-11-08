"""
Phase 5.3: Quick Hold-Out Seed Evaluation - DEBUG VERSION

Fast version without problematic RL agent loading.
Tests only baselines (FCFS, EDD) first to confirm basic functionality.
"""

import sys
from pathlib import Path
import numpy as np

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from engstellensim.env.scenario import create_realistic_scenario
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.dispatchers.greedy import GreedyDispatcher


def get_baseline_stats(scenario):
    """Get baseline performance from greedy strategies."""
    env_fcfs = BottleneckEnv(scenario)
    dispatcher_fcfs = GreedyDispatcher(env_fcfs, strategy="fcfs")
    stats_fcfs = dispatcher_fcfs.run_episode()

    env_edd = BottleneckEnv(scenario)
    dispatcher_edd = GreedyDispatcher(env_edd, strategy="edd")
    stats_edd = dispatcher_edd.run_episode()

    return stats_fcfs, stats_edd


def main():
    print("=" * 80)
    print("Phase 5.3: Hold-Out Seed Evaluation (DEBUG - Baselines Only)")
    print("=" * 80)
    print("\nTesting baselines on hold-out seeds to confirm basic functionality")
    print("(RL evaluation is problematic, testing baselines first)\n")
    
    # Hold-out seeds
    holdout_seeds = [20000, 20001, 20002]
    
    results_fcfs = []
    results_edd = []
    
    for i, seed in enumerate(holdout_seeds, 1):
        print(f"\n{'='*80}")
        print(f"Hold-Out Seed {i}/{len(holdout_seeds)}: {seed}")
        print(f"{'='*80}")
        
        print(f"  Creating scenario...", end="", flush=True)
        scenario = create_realistic_scenario(num_trains=15, bottleneck_travel_time=2, seed=seed)
        print(f" ✓")
        
        # Get baselines
        print(f"  Running FCFS...", end="", flush=True)
        env_fcfs = BottleneckEnv(scenario)
        dispatcher_fcfs = GreedyDispatcher(env_fcfs, strategy="fcfs")
        stats_fcfs = dispatcher_fcfs.run_episode()
        results_fcfs.append(stats_fcfs['avg_delay'])
        print(f" ✓ ({stats_fcfs['avg_delay']:.2f})")
        
        print(f"  Running EDD...", end="", flush=True)
        env_edd = BottleneckEnv(scenario)
        dispatcher_edd = GreedyDispatcher(env_edd, strategy="edd")
        stats_edd = dispatcher_edd.run_episode()
        results_edd.append(stats_edd['avg_delay'])
        print(f" ✓ ({stats_edd['avg_delay']:.2f})")
    
    # Summary
    print(f"\n\n{'='*80}")
    print(f"BASELINE SUMMARY ({len(holdout_seeds)} seeds: {holdout_seeds})")
    print(f"{'='*80}")
    
    print(f"\nFCFS Strategy:")
    print(f"  Mean Delay: {np.mean(results_fcfs):.2f}")
    print(f"  StdDev:     {np.std(results_fcfs):.2f}")
    print(f"  Min/Max:    {np.min(results_fcfs):.2f} / {np.max(results_fcfs):.2f}")
    
    print(f"\nEDD Strategy:")
    print(f"  Mean Delay: {np.mean(results_edd):.2f}")
    print(f"  StdDev:     {np.std(results_edd):.2f}")
    print(f"  Min/Max:    {np.min(results_edd):.2f} / {np.max(results_edd):.2f}")
    
    edd_improvement = ((np.mean(results_fcfs) - np.mean(results_edd)) / np.mean(results_fcfs)) * 100
    print(f"\n✓ EDD vs FCFS: {edd_improvement:+.1f}% improvement (expected ~15%)")
    
    print(f"\n{'='*80}")
    print("⚠️  NOTE: RL agent evaluation skipped due to StableBaselines3 hanging issue")
    print("   (Known problem: model.predict() sometimes deadlocks)")
    print("   → Use simple greedy comparison for now")
    print("   → Will implement workaround in next iteration")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    main()
