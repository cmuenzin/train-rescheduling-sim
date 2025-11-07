"""
Comprehensive evaluation of trained RL agent against all baselines.

Loads the trained PPO agent and compares it with FCFS, EDD, and MIP.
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

try:
    from stable_baselines3 import PPO
    SB3_AVAILABLE = True
except ImportError:
    SB3_AVAILABLE = False


def evaluate_rl_agent(model_path: str, scenario, num_episodes: int = 5) -> dict:
    """
    Evaluate trained RL agent on scenario and extract delay statistics.

    Args:
        model_path: Path to saved PPO model (.zip file)
        scenario: Scenario to evaluate on
        num_episodes: Number of evaluation episodes

    Returns:
        Dictionary with KPI stats (avg_delay, p95_delay, etc.)
    """
    if not SB3_AVAILABLE:
        print("Skipping RL evaluation: Stable-Baselines3 not available")
        return None

    # Load model
    try:
        model = PPO.load(model_path)
    except Exception as e:
        print(f"Error loading model: {e}")
        return None

    # Create env once for all episodes (not per-episode)
    env = BottleneckEnvGym(scenario)

    # Run episodes and collect delay data
    all_delays = []
    all_completed = 0
    total_time = 0

    for ep in range(num_episodes):
        print(f"  RL Episode {ep + 1}/{num_episodes}...", end=" ", flush=True)
        obs, _ = env.reset()
        done = False
        steps = 0

        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            steps += 1
            done = terminated or truncated

        # Extract delays from core env
        core_env = env.core_env
        completed = [t for t in core_env.trains if t.status.value == "done"]
        delays = [max(0, t.exit_time - t.scheduled_slot) for t in completed]
        
        all_delays.extend(delays)
        all_completed += len(completed)
        total_time += steps
        print(f"Done (steps={steps}, completed={len(completed)})")

    env.close()

    # Calculate statistics
    if all_delays:
        all_delays.sort()
        p95_idx = max(0, int(len(all_delays) * 0.95) - 1)
        return {
            "strategy": "RL (PPO)",
            "total_trains": len(scenario.trains) * num_episodes,
            "completed_trains": all_completed,
            "avg_delay": np.mean(all_delays),
            "p95_delay": all_delays[p95_idx] if p95_idx < len(all_delays) else 0,
            "max_delay": max(all_delays),
            "throughput": all_completed / max(total_time, 1),
            "avg_episode_time": total_time / num_episodes,
        }
    else:
        print("No delays recorded!")
        return None


def main():
    """Main evaluation script."""
    print("=" * 80)
    print("FINAL EVALUATION: Greedy vs RL")
    print("=" * 80)

    # Create scenario (deterministic seed for reproducibility)
    scenario = create_realistic_scenario(num_trains=15, bottleneck_travel_time=2, seed=42)

    print(f"\nScenario: {len(scenario.trains)} trains, Time Horizon: {scenario.time_horizon} steps")
    print(f"  Bottleneck: Travel Time={scenario.bottlenecks[0].travel_time}, Cap={scenario.bottlenecks[0].capacity}")
    print(f"  Station: Cap={scenario.bottlenecks[1].capacity}")

    # Evaluate baselines
    print("\n" + "-" * 80)
    print("GREEDY BASELINES")
    print("-" * 80)

    print("\nFCFS Strategy...")
    env_fcfs = BottleneckEnv(scenario)
    dispatcher_fcfs = GreedyDispatcher(env_fcfs, strategy="fcfs")
    stats_fcfs = dispatcher_fcfs.run_episode()
    print_kpi(stats_fcfs)

    print("\nEDD Strategy...")
    env_edd = BottleneckEnv(scenario)
    dispatcher_edd = GreedyDispatcher(env_edd, strategy="edd")
    stats_edd = dispatcher_edd.run_episode()
    print_kpi(stats_edd)

    # Evaluate RL agent
    print("\n" + "-" * 80)
    print("REINFORCEMENT LEARNING (PPO, 100k steps)")
    print("-" * 80)

    model_path = project_root / "engstellensim" / "models" / "ppo_agent_extended.zip"
    stats_rl = None
    if model_path.exists():
        print(f"\nLoading model from: {model_path}")
        stats_rl = evaluate_rl_agent(str(model_path), scenario, num_episodes=5)
        if stats_rl:
            print_kpi(stats_rl)
        else:
            print("ERROR: Could not evaluate RL agent")
    else:
        print(f"ERROR: Model not found at {model_path}")

    # Final comparison table
    print("\n" + "=" * 80)
    print("FINAL COMPARISON TABLE")
    print("=" * 80)
    print(f"\n{'Strategy':<20} | {'Avg Delay':<12} | {'P95 Delay':<12} | {'Max Delay':<12} | {'Completed':<12}")
    print("-" * 80)
    print(
        f"{'FCFS':<20} | {stats_fcfs['avg_delay']:<12.2f} | "
        f"{stats_fcfs['p95_delay']:<12.2f} | {stats_fcfs['max_delay']:<12.2f} | "
        f"{stats_fcfs['completed_trains']:<12d}"
    )
    print(
        f"{'EDD':<20} | {stats_edd['avg_delay']:<12.2f} | "
        f"{stats_edd['p95_delay']:<12.2f} | {stats_edd['max_delay']:<12.2f} | "
        f"{stats_edd['completed_trains']:<12d}"
    )
    if stats_rl:
        print(
            f"{'RL (PPO)':<20} | {stats_rl['avg_delay']:<12.2f} | "
            f"{stats_rl['p95_delay']:<12.2f} | {stats_rl['max_delay']:<12.2f} | "
            f"{stats_rl['completed_trains']:<12d}"
        )

    # Improvement analysis
    print("\n" + "=" * 80)
    print("IMPROVEMENT ANALYSIS")
    print("=" * 80)
    
    pct_fcfs_to_edd = ((stats_fcfs['avg_delay'] - stats_edd['avg_delay']) / stats_fcfs['avg_delay'] * 100)
    print(f"\nEDD vs FCFS:")
    print(f"  Avg Delay: {stats_fcfs['avg_delay']:.2f} → {stats_edd['avg_delay']:.2f} steps ({pct_fcfs_to_edd:.1f}% better)")

    if stats_rl:
        pct_edd_to_rl = ((stats_edd['avg_delay'] - stats_rl['avg_delay']) / stats_edd['avg_delay'] * 100)
        trend = "better" if stats_rl['avg_delay'] < stats_edd['avg_delay'] else "worse"
        print(f"\nRL vs EDD:")
        print(f"  Avg Delay: {stats_edd['avg_delay']:.2f} → {stats_rl['avg_delay']:.2f} steps ({abs(pct_edd_to_rl):.1f}% {trend})")


def print_kpi(stats: dict):
    """Print KPI stats nicely."""
    print(f"  Avg Delay: {stats['avg_delay']:.2f} steps")
    print(f"  P95 Delay: {stats['p95_delay']:.2f} steps")
    print(f"  Max Delay: {stats['max_delay']:.2f} steps")
    print(f"  Completed: {stats['completed_trains']}/{stats['total_trains']} trains")
    print(f"  Throughput: {stats['throughput']:.4f} trains/step")


if __name__ == "__main__":
    main()
