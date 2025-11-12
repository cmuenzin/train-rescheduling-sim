"""Unified Benchmark Orchestrator – Central hub for all dispatcher & RL evaluations.

Orchestrates evaluation of:
- Classical Dispatchers (FCFS, EDD, Constraint, Adaptive)
- Optimization-based Dispatcher (MIP)
- RL Agents (4 different training strategies)

Provides unified results collection, analysis, and thesis-ready output.
"""

import json
import csv
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Tuple
import numpy as np
from datetime import datetime

from engstellensim.config.scenario_loader import YAMLScenarioLoader
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.env.scenario import TrainStatus
from engstellensim.dispatchers.greedy import GreedyDispatcher


@dataclass
class BenchmarkResult:
    """Single benchmark result."""
    scenario_name: str
    dispatcher_name: str
    strategy_type: str  # "greedy" | "optimization" | "rl"
    seed: int
    success: bool
    completed_trains: int
    total_trains: int
    completion_rate: float
    avg_delay: float
    max_delay: float
    p95_delay: float
    utilization: float  # Bottleneck utilization (%) based on actual completion time
    last_exit_time: int  # Time when last train exited bottleneck
    steps: int  # Simulation final_time (may differ from last_exit_time for RL)
    timestamp: str
    raw_delays: List[float] = None  # For multi-seed p95 recalculation (optional)


class BenchmarkOrchestrator:
    """Central orchestrator for all benchmarks."""
    
    def __init__(self, scenarios_dir: Optional[Path] = None):
        """Initialize orchestrator.
        
        Args:
            scenarios_dir: Path to scenarios directory. Auto-detected if None.
        """
        if scenarios_dir is None:
            scenarios_dir = Path(__file__).parent.parent / "config" / "scenarios"
        
        self.scenarios_dir = scenarios_dir
        self.loader = YAMLScenarioLoader(str(scenarios_dir))
        self.results: List[BenchmarkResult] = []
        
        # RL evaluation: Only scenarios with 15 trains (compatible observation space)
        self.rl_scenario_names = ["scenario_A", "scenario_B", "scenario_H"]
        
        # Classical dispatchers: All scenarios (demonstrate scalability)
        self.classical_scenario_names = ["scenario_A", "scenario_B", "scenario_C", "scenario_D",
                                          "scenario_E", "scenario_F", "scenario_G", "scenario_H",
                                          "scenario_I", "scenario_J", "scenario_K", "scenario_L"]
        
        # Default: Use classical scenarios
        self.scenario_names = self.classical_scenario_names
    
    def benchmark_classical_dispatchers(
        self,
        dispatcher_configs: Dict[str, callable],
        seed: int = 42,
    ) -> List[BenchmarkResult]:
        """Benchmark classical dispatchers (Greedy, EDD, Constraint, Adaptive).
        
        Args:
            dispatcher_configs: Dict of {name: dispatcher_class or callable}
            seed: Random seed for reproducibility
        
        Returns:
            List of BenchmarkResult objects
        """
        print("\n" + "="*80)
        print("BENCHMARKING CLASSICAL DISPATCHERS")
        print("="*80 + "\n")
        
        results = []
        
        for scenario_name in self.scenario_names:
            print(f"Scenario {scenario_name.upper()}:")
            
            scenario = self.loader.load_scenario(scenario_name, seed=seed)
            
            for dispatcher_name, dispatcher_config in dispatcher_configs.items():
                try:
                    env = BottleneckEnv(scenario)
                    dispatcher = dispatcher_config(env) if callable(dispatcher_config) else dispatcher_config
                    
                    # Run complete episode using dispatcher's run_episode() method
                    # (All dispatchers have run_episode(): GreedyDispatcher, ConstraintDispatcher, AdaptiveDispatcher)
                    stats = dispatcher.run_episode()
                    total_trains = len(env.trains)
                    steps = env.time  # Final simulation time
                    
                    result = BenchmarkResult(
                        scenario_name=scenario_name,
                        dispatcher_name=dispatcher_name,
                        strategy_type="greedy",
                        seed=seed,
                        success=stats["completion_rate"] > 0.99,
                        completed_trains=stats["completed_trains"],
                        total_trains=total_trains,
                        completion_rate=stats["completion_rate"],
                        avg_delay=stats["avg_delay"],
                        max_delay=stats["max_delay"],
                        p95_delay=stats["p95_delay"],
                        utilization=stats.get("utilization", 0.0),
                        last_exit_time=stats.get("last_exit_time", 0),
                        steps=steps,
                        timestamp=datetime.now().isoformat(),
                        raw_delays=stats.get("raw_delays", []),
                    )
                    
                    results.append(result)
                    self.results.append(result)
                    
                    print(f"  {dispatcher_name:15} | "
                          f"Completed: {stats['completed_trains']:2}/{total_trains:2} | "
                          f"Avg Delay: {stats['avg_delay']:6.2f} | "
                          f"Util: {stats.get('utilization', 0.0)*100:5.1f}%")
                
                except Exception as e:
                    print(f"  {dispatcher_name:15} | ERROR: {e}")
                    result = BenchmarkResult(
                        scenario_name=scenario_name,
                        dispatcher_name=dispatcher_name,
                        strategy_type="greedy",
                        seed=seed,
                        success=False,
                        completed_trains=0,
                        total_trains=0,
                        completion_rate=0.0,
                        avg_delay=0.0,
                        max_delay=0.0,
                        p95_delay=0.0,
                        utilization=0.0,
                        last_exit_time=0,
                        steps=0,
                        timestamp=datetime.now().isoformat(),
                        raw_delays=[],
                    )
                    results.append(result)
                    self.results.append(result)
            
            print()
        
        return results
    
    def benchmark_rl_agents(
        self,
        rl_agents: Dict[str, tuple],  # {strategy_name: (agent, model_path)}
        seeds: Optional[List[int]] = None,
    ) -> List[BenchmarkResult]:
        """Benchmark RL agents (all 4 strategies).
        
        Note: Only evaluates on scenarios A, B, H (15 trains) due to fixed observation space.
        
        Args:
            rl_agents: Dict of {strategy_name: (trained_agent, model_path)}
            seeds: Seeds to test. Defaults to [42, 123, 456, 789, 999]
        
        Returns:
            List of BenchmarkResult objects
        """
        from stable_baselines3 import PPO
        from engstellensim.env.env_wrapper import BottleneckEnvGym
        
        if seeds is None:
            seeds = [42, 123, 456, 789, 999]
        
        print("\n" + "="*80)
        print("BENCHMARKING RL AGENTS (Scenarios A, B, H only)")
        print("="*80 + "\n")
        
        results = []
        
        # Use only RL-compatible scenarios (15 trains)
        for scenario_name in self.rl_scenario_names:
            print(f"Scenario {scenario_name.upper()}:")
            
            for strategy_name, (agent, _) in rl_agents.items():
                scenario_results = []
                
                for seed in seeds:
                    try:
                        scenario = self.loader.load_scenario(scenario_name, seed=seed)
                        gym_env = BottleneckEnvGym(scenario)
                        
                        # Run episode
                        obs, _ = gym_env.reset()
                        done = False
                        steps = 0
                        
                        while not done and steps < 1000:
                            action, _ = agent.predict(obs, deterministic=True)
                            obs, reward, done, truncated, _ = gym_env.step(action)
                            steps += 1
                            done = done or truncated
                        
                        stats = gym_env.core_env.get_completion_stats()
                        total_trains = len(gym_env.core_env.trains)
                        
                        result = BenchmarkResult(
                            scenario_name=scenario_name,
                            dispatcher_name=strategy_name,
                            strategy_type="rl",
                            seed=seed,
                            success=stats["completion_rate"] > 0.99,
                            completed_trains=stats["completed_trains"],
                            total_trains=total_trains,
                            completion_rate=stats["completion_rate"],
                            avg_delay=stats["avg_delay"],
                            max_delay=stats["max_delay"],
                            p95_delay=stats["p95_delay"],
                            utilization=stats.get("utilization", 0.0),
                            last_exit_time=stats.get("last_exit_time", 0),
                            steps=steps,
                            timestamp=datetime.now().isoformat(),
                            raw_delays=stats.get("raw_delays", []),
                        )
                        scenario_results.append(result)
                        self.results.append(result)
                    
                    except Exception as e:
                        print(f"  {strategy_name} (seed {seed}): ERROR - {e}")
                
                if scenario_results:
                    avg_delay = np.mean([r.avg_delay for r in scenario_results])
                    std_delay = np.std([r.avg_delay for r in scenario_results])
                    avg_util = np.mean([r.utilization for r in scenario_results])
                    print(f"  {strategy_name:20} | "
                          f"Avg Delay: {avg_delay:6.2f} ± {std_delay:5.2f} | "
                          f"Util: {avg_util*100:5.1f}% | "
                          f"Completion: {np.mean([r.completion_rate for r in scenario_results]):.1%}")
            
            print()
        
        return results
    
    def generate_comparison_table(self, output_file: Optional[Path] = None) -> str:
        """Generate comparison table across all dispatchers for all scenarios.
        
        Args:
            output_file: Optional CSV file to save results
        
        Returns:
            CSV-formatted string
        """
        print("\n" + "="*80)
        print("GENERATING COMPARISON TABLE")
        print("="*80 + "\n")
        
        # Group by scenario
        results_by_scenario = {}
        for result in self.results:
            if result.scenario_name not in results_by_scenario:
                results_by_scenario[result.scenario_name] = []
            results_by_scenario[result.scenario_name].append(result)
        
        # Generate CSV
        fieldnames = [
            "scenario", "dispatcher", "type", "completion_rate",
            "avg_delay", "max_delay", "p95_delay", "utilization", 
            "last_exit_time", "episode_steps", "success"
        ]
        
        csv_lines = [",".join(fieldnames)]
        
        for scenario_name in self.scenario_names:
            if scenario_name not in results_by_scenario:
                continue
            
            for result in results_by_scenario[scenario_name]:
                csv_lines.append(
                    f"{result.scenario_name},{result.dispatcher_name},"
                    f"{result.strategy_type},{result.completion_rate:.3f},"
                    f"{result.avg_delay:.2f},{result.max_delay:.2f},"
                    f"{result.p95_delay:.2f},{result.utilization:.4f},"
                    f"{result.last_exit_time},{result.steps},{result.success}"
                )
        
        csv_content = "\n".join(csv_lines)
        
        if output_file:
            output_file.parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, "w") as f:
                f.write(csv_content)
            print(f"✓ Comparison table saved to {output_file}")
        
        return csv_content
    
    def generate_summary_report(self) -> Dict[str, dict]:
        """Generate summary statistics per dispatcher.
        
        Returns:
            Dictionary with summary for each dispatcher
        """
        print("\n" + "="*80)
        print("GENERATING SUMMARY REPORT")
        print("="*80 + "\n")
        
        summary = {}
        
        # Group by dispatcher
        by_dispatcher = {}
        for result in self.results:
            if result.dispatcher_name not in by_dispatcher:
                by_dispatcher[result.dispatcher_name] = []
            by_dispatcher[result.dispatcher_name].append(result)
        
        # Calculate statistics
        for dispatcher_name, results_list in by_dispatcher.items():
            completion_rates = [r.completion_rate for r in results_list]
            avg_delays = [r.avg_delay for r in results_list]
            max_delays = [r.max_delay for r in results_list]
            utilizations = [r.utilization for r in results_list]
            last_exit_times = [r.last_exit_time for r in results_list]
            success_count = sum(1 for r in results_list if r.success)
            
            summary[dispatcher_name] = {
                "num_evaluations": len(results_list),
                "success_rate": success_count / len(results_list),
                "completion_rate": {
                    "mean": float(np.mean(completion_rates)),
                    "std": float(np.std(completion_rates)),
                    "min": float(np.min(completion_rates)),
                    "max": float(np.max(completion_rates)),
                },
                "avg_delay": {
                    "mean": float(np.mean(avg_delays)),
                    "std": float(np.std(avg_delays)),
                    "min": float(np.min(avg_delays)),
                    "max": float(np.max(avg_delays)),
                },
                "max_delay": {
                    "mean": float(np.mean(max_delays)),
                    "std": float(np.std(max_delays)),
                    "min": float(np.min(max_delays)),
                    "max": float(np.max(max_delays)),
                },
                "utilization": {
                    "mean": float(np.mean(utilizations)),
                    "std": float(np.std(utilizations)),
                    "min": float(np.min(utilizations)),
                    "max": float(np.max(utilizations)),
                },
                "last_exit_time": {
                    "mean": float(np.mean(last_exit_times)),
                    "std": float(np.std(last_exit_times)),
                    "min": float(np.min(last_exit_times)),
                    "max": float(np.max(last_exit_times)),
                },
            }
        
        # Print report
        print("Dispatcher Performance Summary:\n")
        print(f"{'Dispatcher':<20} {'Success':<12} {'Completion':<15} {'Avg Delay':<15} {'Util%':<10} {'ExitTime':<12}")
        print("-" * 100)
        
        for dispatcher_name in sorted(summary.keys()):
            stats = summary[dispatcher_name]
            print(
                f"{dispatcher_name:<20} "
                f"{stats['success_rate']:.1%}         "
                f"{stats['completion_rate']['mean']:.1%}         "
                f"{stats['avg_delay']['mean']:>6.2f}±{stats['avg_delay']['std']:<5.2f} "
                f"{stats['utilization']['mean']*100:>7.1f}% "
                f"{stats['last_exit_time']['mean']:>7.1f}±{stats['last_exit_time']['std']:<5.1f}"
            )
        
        return summary
    
    def save_results_json(self, output_file: Path) -> None:
        """Save all results as JSON.
        
        Args:
            output_file: Path to JSON file
        """
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        results_dicts = [asdict(r) for r in self.results]
        with open(output_file, "w") as f:
            json.dump(results_dicts, f, indent=2)
        
        print(f"✓ Results saved to {output_file}")
    
    def generate_scenario_reports(self, output_dir: Path) -> None:
        """Generate per-scenario comparison reports.
        
        Creates CSV files for each scenario with all dispatchers compared.
        Also generates cross-scenario summary table.
        Automatically runs after evaluation completes.
        
        Args:
            output_dir: Directory for scenario reports
        """
        from engstellensim.evaluation.scenario_reports import generate_all_scenario_reports
        from engstellensim.evaluation.cross_scenario_summary import generate_cross_scenario_summary
        
        print("\n📊 Generating scenario-wise comparison reports...")
        results_file = output_dir.parent / "benchmark_results.json"
        reports_dir = output_dir.parent / "scenario_reports"
        
        if results_file.exists():
            # Per-scenario detailed reports
            count = generate_all_scenario_reports(results_file, reports_dir)
            print(f"✓ Generated {count} scenario reports in {reports_dir}")
            
            # Cross-scenario summary
            summary_path = reports_dir / "_cross_scenario_summary.csv"
            generate_cross_scenario_summary(results_file, summary_path)
        else:
            print(f"⚠ Warning: Could not find {results_file} for report generation")
