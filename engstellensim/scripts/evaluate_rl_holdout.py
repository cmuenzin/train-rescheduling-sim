"""
Hold-Out Seed Evaluation for RL Agents (Phase 5.3)

Evaluates both:
- Original single-seed agent (ppo_agent_extended, trained on seed=42)
- New multi-seed agent (ppo_agent_multiseed, trained on random seeds)

On completely new hold-out seeds (20000-20004) to measure generalization.

Expected: Multi-seed model generalizes better (lower mean, lower std dev)
"""

import sys
from pathlib import Path
import numpy as np

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from engstellensim.env.scenario import create_realistic_scenario
from engstellensim.env.env_wrapper import BottleneckEnvGym
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.dispatchers.greedy import GreedyDispatcher

try:
    from stable_baselines3 import PPO
    SB3_AVAILABLE = True
except ImportError:
    SB3_AVAILABLE = False


def get_baseline_stats(scenario):
    """Get baseline performance from greedy strategies."""
    env_fcfs = BottleneckEnv(scenario)
    dispatcher_fcfs = GreedyDispatcher(env_fcfs, strategy="fcfs")
    stats_fcfs = dispatcher_fcfs.run_episode()

    env_edd = BottleneckEnv(scenario)
    dispatcher_edd = GreedyDispatcher(env_edd, strategy="edd")
    stats_edd = dispatcher_edd.run_episode()

    return stats_fcfs, stats_edd


def evaluate_rl_agent(model, scenario, num_episodes=10):
    """
    Evaluate RL agent on a specific scenario.
    
    Returns:
        Dict with 'avg_delay', 'p95_delay', 'max_delay' metrics
    """
    env = BottleneckEnvGym(scenario)
    
    delays = []
    for ep in range(num_episodes):
        obs, _ = env.reset()
        episode_reward = 0
        done = False
        
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            done = terminated or truncated
        
        # Get scenario stats from core env
        stats = env.core_env.compute_stats()
        delays.append(stats['avg_delay'])
    
    return {
        'avg_delay': np.mean(delays),
        'std_delay': np.std(delays),
        'min_delay': np.min(delays),
        'max_delay': np.max(delays),
    }


def main():
    if not SB3_AVAILABLE:
        print("ERROR: Stable-Baselines3 required")
        return
    
    print("=" * 80)
    print("Phase 5.3: Hold-Out Seed Evaluation")
    print("=" * 80)
    print("\nEvaluating RL generalization on completely NEW hold-out seeds")
    print("Seeds: 20000, 20001, 20002, 20003, 20004")
    print("(These were NOT seen during training)\n")
    
    # Load models
    model_path_single = project_root / "engstellensim" / "models" / "ppo_agent_extended.zip"
    model_path_multi = project_root / "engstellensim" / "models" / "ppo_agent_multiseed.zip"
    
    if not model_path_single.exists():
        print(f"ERROR: {model_path_single} not found")
        print("Please run Phase 4 (single-seed training) first")
        return
    
    if not model_path_multi.exists():
        print(f"ERROR: {model_path_multi} not found")
        print("Phase 5.2 (multi-seed training) is still running or incomplete")
        return
    
    print("Loading models...")
    model_single = PPO.load(str(model_path_single))
    model_multi = PPO.load(str(model_path_multi))
    print("✓ Models loaded\n")
    
    # Hold-out seeds
    holdout_seeds = [20000, 20001, 20002, 20003, 20004]
    
    results_single = []
    results_multi = []
    results_fcfs = []
    results_edd = []
    
    for seed in holdout_seeds:
        print(f"\n{'='*80}")
        print(f"Hold-Out Seed: {seed}")
        print(f"{'='*80}")
        
        scenario = create_realistic_scenario(num_trains=15, bottleneck_travel_time=2, seed=seed)
        
        # Get baselines
        print("Computing baseline strategies...")
        stats_fcfs, stats_edd = get_baseline_stats(scenario)
        results_fcfs.append(stats_fcfs['avg_delay'])
        results_edd.append(stats_edd['avg_delay'])
        print(f"  FCFS: {stats_fcfs['avg_delay']:.2f}")
        print(f"  EDD:  {stats_edd['avg_delay']:.2f}")
        
        # Evaluate single-seed model
        print("Evaluating single-seed model (ppo_agent_extended)...")
        stats_single = evaluate_rl_agent(model_single, scenario, num_episodes=5)
        results_single.append(stats_single['avg_delay'])
        print(f"  RL (single-seed): {stats_single['avg_delay']:.2f}")
        
        # Evaluate multi-seed model
        print("Evaluating multi-seed model (ppo_agent_multiseed)...")
        stats_multi = evaluate_rl_agent(model_multi, scenario, num_episodes=5)
        results_multi.append(stats_multi['avg_delay'])
        print(f"  RL (multi-seed):  {stats_multi['avg_delay']:.2f}")
    
    # Summary
    print(f"\n\n{'='*80}")
    print("HOLD-OUT EVALUATION SUMMARY (5 seeds: 20000-20004)")
    print(f"{'='*80}")
    
    print(f"\nFCFS Strategy:")
    print(f"  Mean Delay: {np.mean(results_fcfs):.2f}")
    print(f"  StdDev:     {np.std(results_fcfs):.2f}")
    print(f"  Min/Max:    {np.min(results_fcfs):.2f} / {np.max(results_fcfs):.2f}")
    
    print(f"\nEDD Strategy:")
    print(f"  Mean Delay: {np.mean(results_edd):.2f}")
    print(f"  StdDev:     {np.std(results_edd):.2f}")
    print(f"  Min/Max:    {np.min(results_edd):.2f} / {np.max(results_edd):.2f}")
    
    print(f"\nRL (Single-Seed Trained):")
    print(f"  Mean Delay: {np.mean(results_single):.2f}")
    print(f"  StdDev:     {np.std(results_single):.2f}")
    print(f"  Min/Max:    {np.min(results_single):.2f} / {np.max(results_single):.2f}")
    
    print(f"\nRL (Multi-Seed Trained) ← EXPECTED BEST:")
    print(f"  Mean Delay: {np.mean(results_multi):.2f}")
    print(f"  StdDev:     {np.std(results_multi):.2f}")
    print(f"  Min/Max:    {np.min(results_multi):.2f} / {np.max(results_multi):.2f}")
    
    # Compute improvements
    multi_vs_single = ((np.mean(results_single) - np.mean(results_multi)) / np.mean(results_single)) * 100
    multi_vs_edd = ((np.mean(results_edd) - np.mean(results_multi)) / np.mean(results_edd)) * 100
    
    print(f"\n{'='*80}")
    print("GENERALIZATION IMPROVEMENTS")
    print(f"{'='*80}")
    print(f"Multi-Seed vs Single-Seed: {multi_vs_single:+.1f}%")
    print(f"Multi-Seed vs EDD:         {multi_vs_edd:+.1f}%")
    
    if multi_vs_single > 0:
        print(f"\n✓ Multi-Seed model GENERALIZES BETTER (lower average delay)")
    else:
        print(f"\n✗ Single-Seed model performs better on hold-out seeds")
        print(f"  → Multi-seed training may need more epochs or different seed distribution")


if __name__ == "__main__":
    main()
