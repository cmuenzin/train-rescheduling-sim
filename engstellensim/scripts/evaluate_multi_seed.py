"""
Multi-seed evaluation of all strategies.

Tests FCFS, EDD, MIP, and RL across different random seeds to show robustness.
"""

import sys
from pathlib import Path
import numpy as np

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from engstellensim.env.scenario import create_realistic_scenario
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.env.env_wrapper import BottleneckEnvGym
from engstellensim.dispatchers.greedy import GreedyDispatcher
from engstellensim.dispatchers.mip_dispatcher import MIPDispatcher

try:
    from stable_baselines3 import PPO
    SB3_AVAILABLE = True
except ImportError:
    SB3_AVAILABLE = False


def evaluate_seed(seed: int):
    """Evaluate all strategies on a specific seed."""
    print(f"\n{'='*70}")
    print(f"Seed {seed:3d}")
    print(f"{'='*70}")
    
    scenario = create_realistic_scenario(num_trains=15, bottleneck_travel_time=2, seed=seed)
    
    results = {"seed": seed}
    
    # FCFS
    env_fcfs = BottleneckEnv(scenario)
    disp_fcfs = GreedyDispatcher(env_fcfs, strategy="fcfs")
    results["fcfs"] = disp_fcfs.run_episode()
    
    # EDD
    env_edd = BottleneckEnv(scenario)
    disp_edd = GreedyDispatcher(env_edd, strategy="edd")
    results["edd"] = disp_edd.run_episode()
    
    # MIP (k=10)
    env_mip = BottleneckEnv(scenario)
    disp_mip = MIPDispatcher(env_mip, horizon_k=10)
    results["mip"] = disp_mip.run_episode()
    
    # RL
    results["rl"] = None
    if SB3_AVAILABLE:
        try:
            model_path = project_root / "engstellensim" / "models" / "ppo_agent_extended.zip"
            if model_path.exists():
                model = PPO.load(str(model_path))
                env_rl = BottleneckEnvGym(scenario)
                obs, _ = env_rl.reset()
                done = False
                while not done:
                    action, _ = model.predict(obs, deterministic=True)
                    obs, reward, terminated, truncated, info = env_rl.step(action)
                    done = terminated or truncated
                
                core_env = env_rl.core_env
                completed = [t for t in core_env.trains if t.status.value == "done"]
                delays = [max(0, t.exit_time - t.scheduled_slot) for t in completed]
                
                if delays:
                    delays.sort()
                    p95_idx = max(0, int(len(delays) * 0.95) - 1)
                    results["rl"] = {
                        "avg_delay": np.mean(delays),
                        "p95_delay": delays[p95_idx],
                        "max_delay": max(delays),
                        "completed_trains": len(completed),
                    }
        except Exception as e:
            print(f"  RL evaluation error: {e}")
    
    # Print results for this seed
    print(f"{'Strategy':<12} | {'Avg Delay':>10} | {'P95 Delay':>10} | {'Max Delay':>10}")
    print("-" * 60)
    for strategy in ["fcfs", "edd", "mip", "rl"]:
        if results[strategy]:
            stats = results[strategy]
            print(
                f"{strategy.upper():<12} | "
                f"{stats['avg_delay']:>10.2f} | "
                f"{stats['p95_delay']:>10.2f} | "
                f"{stats['max_delay']:>10.2f}"
            )
    
    return results


def main():
    """Main evaluation over multiple seeds."""
    print("=" * 70)
    print("MULTI-SEED EVALUATION: Robustness Analysis")
    print("=" * 70)
    
    seeds = [42, 123, 456, 789, 999]  # Different random seeds
    all_results = []
    
    for seed in seeds:
        result = evaluate_seed(seed)
        all_results.append(result)
    
    # Summary statistics
    print("\n" + "=" * 70)
    print("SUMMARY STATISTICS (across all seeds)")
    print("=" * 70)
    
    strategies = ["fcfs", "edd", "mip", "rl"]
    summary = {}
    
    for strategy in strategies:
        delays = [r[strategy]["avg_delay"] for r in all_results if r[strategy] is not None]
        if delays:
            summary[strategy] = {
                "mean": np.mean(delays),
                "std": np.std(delays),
                "min": np.min(delays),
                "max": np.max(delays),
            }
    
    print(f"\n{'Strategy':<12} | {'Mean Delay':>12} | {'Std Dev':>10} | {'Min':>8} | {'Max':>8}")
    print("-" * 70)
    for strategy in strategies:
        if strategy in summary:
            s = summary[strategy]
            print(
                f"{strategy.upper():<12} | "
                f"{s['mean']:>12.2f} | "
                f"{s['std']:>10.2f} | "
                f"{s['min']:>8.2f} | "
                f"{s['max']:>8.2f}"
            )
    
    # Analysis
    print("\n" + "=" * 70)
    print("ANALYSIS")
    print("=" * 70)
    
    if "edd" in summary and "rl" in summary:
        edd_mean = summary["edd"]["mean"]
        rl_mean = summary["rl"]["mean"]
        improvement = (edd_mean - rl_mean) / edd_mean * 100
        
        print(f"\nRL vs EDD:")
        print(f"  RL avg delay:   {rl_mean:.2f} steps")
        print(f"  EDD avg delay:  {edd_mean:.2f} steps")
        print(f"  Improvement:    {improvement:.1f}%")
        print(f"  RL Std Dev:     {summary['rl']['std']:.2f} steps (robustness)")
        print(f"  EDD Std Dev:    {summary['edd']['std']:.2f} steps")
        
        if summary["rl"]["std"] < summary["edd"]["std"]:
            print(f"  ✅ RL is more stable across different scenarios!")
        else:
            print(f"  ⚠️  RL has higher variance - may be overfitted to Scenario A")


if __name__ == "__main__":
    main()
