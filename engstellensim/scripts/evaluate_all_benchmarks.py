"""Unified Benchmark Evaluator – Central orchestration of all evaluations.

Evaluates:
1. Classical Dispatchers (FCFS, EDD, Constraint, Adaptive)
2. RL Agents (Baseline, Conservative, Aggressive, Curriculum)

Produces:
- Unified comparison table
- Summary statistics
- Multi-seed robustness analysis
- Thesis-ready output

─────────────────────────────────────────────────────────────────────────────
HINWEIS: Diese Datei wurde mit Unterstützung von KI-Tools erstellt.

Verwendeter Prompt (Oktober 2025):
"Erstelle ein einheitliches Benchmark-Script das FCFS, EDD, MIP auf allen 12 
Szenarien (seed=42) und 4 RL-Strategien auf Szenarien A,B,H mit 5 Seeds 
[42,123,456,789,999] evaluiert. Sammle KPIs (avg_delay, p95, max, 
completion_rate, utilization) und exportiere zu CSV mit statistischen 
Zusammenfassungen."

KI-Modell: Claude Sonnet 4.5 (Anthropic)
Manuelle Review: Szenario-Ladung, Seed-Handling und KPI-Aggregation verifiziert
Validierung: Erzeugt 96 Evaluationen gemäß Thesis-Anforderungen
─────────────────────────────────────────────────────────────────────────────
"""

import sys
from pathlib import Path
import numpy as np
from stable_baselines3 import PPO

from engstellensim.benchmark import BenchmarkOrchestrator
from engstellensim.dispatchers.greedy import GreedyDispatcher
from engstellensim.dispatchers.mip_dispatcher import MIPDispatcher
from engstellensim.dispatchers.constraint_dispatcher import ConstraintDispatcher
from engstellensim.dispatchers.adaptive_dispatcher import AdaptiveDispatcher
from engstellensim.rl import get_config


def get_classical_dispatchers():
    """Get all classical dispatcher constructors."""
    return {
        "FCFS": lambda env: GreedyDispatcher(env, strategy="fcfs"),
        "EDD": lambda env: GreedyDispatcher(env, strategy="edd"),
        "MIP": lambda env: MIPDispatcher(env, horizon_k=5),
        # Note: Constraint & Adaptive dispatchers use .decide() interface (Option 3)
        # and don't have .run_episode() method yet. Skipping for now.
        # "Constraint": lambda env: ConstraintDispatcher(env),
        # "Adaptive": lambda env: AdaptiveDispatcher(env),
    }


def load_rl_agents():
    """Load all trained RL agents.
    
    Returns:
        Dictionary {strategy_name: (agent, model_path)}
    """
    agents = {}
    strategies = ["baseline", "conservative", "aggressive", "curriculum"]
    
    models_dir = Path(__file__).parent.parent / "models"
    
    for strategy in strategies:
        model_path = models_dir / f"ppo_{strategy}_multiseed.zip"
        
        if model_path.exists():
            try:
                agent = PPO.load(str(model_path))
                agents[f"RL-{strategy.upper()}"] = (agent, str(model_path))
                print(f"[OK] Loaded {strategy} agent from {model_path}")
            except Exception as e:
                print(f"[ERROR] Failed to load {strategy} agent: {e}")
        else:
            print(f"[WARNING] Agent not found: {model_path}")
    
    return agents


def main():
    """Run unified benchmark evaluation."""
    
    print("\n" + "="*80)
    print("UNIFIED BENCHMARK ORCHESTRATOR")
    print("="*80 + "\n")
    
    # Initialize orchestrator
    orchestrator = BenchmarkOrchestrator()
    
    # 1. Benchmark classical dispatchers
    print("STEP 1: Benchmarking Classical Dispatchers...")
    print("-" * 80)
    classical_dispatchers = get_classical_dispatchers()
    classical_results = orchestrator.benchmark_classical_dispatchers(
        classical_dispatchers,
        seed=42
    )
    
    # 2. Benchmark RL agents (if available)
    print("\nSTEP 2: Benchmarking RL Agents...")
    print("-" * 80)
    rl_agents = load_rl_agents()
    
    if rl_agents:
        rl_results = orchestrator.benchmark_rl_agents(
            rl_agents,
            seeds=[42, 123, 456, 789, 999]
        )
        print(f"\n✓ Evaluated {len(rl_agents)} RL strategies")
    else:
        print("\n⚠️  No trained RL agents found. Skipping RL benchmark.")
        print("   Run Phase 2 training scripts first:")
        print("   - python engstellensim/scripts/run_rl_strategy_baseline.py")
        print("   - python engstellensim/scripts/run_rl_strategy_conservative.py")
        print("   - python engstellensim/scripts/run_rl_strategy_aggressive.py")
        print("   - python engstellensim/scripts/run_rl_strategy_curriculum.py")
    
    # 3. Generate comparison table
    print("\nSTEP 3: Generating Results...")
    print("-" * 80)
    
    results_dir = Path(__file__).parent.parent / "results"
    results_dir.mkdir(exist_ok=True)
    
    # Save CSV comparison
    csv_path = results_dir / "benchmark_comparison.csv"
    orchestrator.generate_comparison_table(output_file=csv_path)
    
    # Save JSON results
    json_path = results_dir / "benchmark_results.json"
    orchestrator.save_results_json(json_path)
    
    # Generate summary
    summary = orchestrator.generate_summary_report()
    
    # Save summary as JSON
    import json
    summary_path = results_dir / "benchmark_summary.json"
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"✓ Summary saved to {summary_path}")
    
    # Generate scenario-wise comparison reports
    orchestrator.generate_scenario_reports(results_dir)
    
    print("\n" + "="*80)
    print("BENCHMARK COMPLETE")
    print("="*80)
    print(f"\nResults saved to: {results_dir}/")
    print(f"  - benchmark_comparison.csv (all results)")
    print(f"  - benchmark_summary.json (summary statistics)")
    print(f"  - benchmark_results.json (detailed results)")
    print(f"  - scenario_reports/*.csv (per-scenario comparison tables)")
    print("\nNext: Use these results for thesis tables and analysis!")


if __name__ == "__main__":
    main()
