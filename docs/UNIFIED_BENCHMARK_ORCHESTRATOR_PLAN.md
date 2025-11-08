# Unified Benchmark Orchestrator – Phase 6 Enhancement
**Branch**: `feature/rl-comparison`  
**Goal**: Single entry point for all benchmarks (Classical, MIP, RL)  
**Date**: November 8, 2025

---

## 🎯 The Vision

Instead of:
```
run_greedy.py         # Classical (FCFS, EDD)
run_mip.py            # MIP Optimization
run_full_evaluation.py # Classical evaluation
run_rl_train_extended.py # RL training
evaluate_rl_strategies.py # RL evaluation (new)
```

You want:
```
benchmark_orchestrator.py  # ONE ENTRY POINT
├─ Train all strategies (4 RL + Classical + MIP)
├─ Evaluate all strategies on all scenarios
├─ Generate unified comparison table
└─ Create publication-ready results
```

**This is EXCELLENT for thesis!** Shows:
- ✅ Systematic methodology
- ✅ Fair comparison (same protocols)
- ✅ Reproducibility
- ✅ Professional research approach

---

## 📊 Architecture: Benchmark Orchestrator

```
┌─────────────────────────────────────────────────────────────┐
│          UNIFIED BENCHMARK ORCHESTRATOR                     │
│         (benchmark_orchestrator.py)                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  INPUT:                                                    │
│  ├─ scenarios: [A-L] or custom                            │
│  ├─ strategies: all | classical | rl | mip                │
│  ├─ seeds: training & hold-out                            │
│  └─ config: test_size, n_seeds, output_dir               │
│                                                             │
│  EXECUTION PHASES:                                         │
│  ├─ Phase 1: Setup (load configs, create dirs)           │
│  ├─ Phase 2: Train all RL strategies (if needed)         │
│  ├─ Phase 3: Evaluate classical & MIP (quick)           │
│  ├─ Phase 4: Evaluate all RL strategies                 │
│  └─ Phase 5: Aggregate & generate reports               │
│                                                             │
│  OUTPUT:                                                   │
│  ├─ results/unified_benchmark/                            │
│  │  ├─ benchmark_results_full.csv (all data)             │
│  │  ├─ benchmark_summary.csv (aggregated)                │
│  │  ├─ benchmark_comparison.md (thesis-ready)            │
│  │  ├─ plots/                                             │
│  │  │  ├─ all_strategies_performance.png                 │
│  │  │  ├─ performance_vs_training_time.png               │
│  │  │  ├─ generalization_comparison.png                  │
│  │  │  └─ robustness_analysis.png                        │
│  │  └─ logs/ (detailed execution logs)                   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔧 Implementation Architecture

### File Structure (NEW)
```
engstellensim/
├─ benchmarks/  (NEW!)
│  ├─ __init__.py
│  ├─ orchestrator.py          # Main orchestrator class
│  ├─ strategy_runner.py       # Base runner for all strategies
│  ├─ classical_runner.py      # FCFS, EDD, Constraint, Adaptive
│  ├─ mip_runner.py            # MIP dispatcher
│  ├─ rl_runner.py             # All 4 RL strategies
│  └─ result_aggregator.py     # Collect & compare results
│
├─ scripts/
│  ├─ benchmark_orchestrator.py  (MAIN ENTRY POINT)
│  ├─ run_rl_strategy_baseline.py
│  ├─ run_rl_strategy_conservative.py
│  ├─ run_rl_strategy_aggressive.py
│  ├─ run_rl_strategy_curriculum.py
│  └─ (existing scripts unchanged)
│
└─ config/
   ├─ benchmark_config.yaml    # Central configuration
   └─ (existing configs)
```

---

## 🏗️ Core Classes

### 1. `BenchmarkOrchestrator` (orchestrator.py)

```python
class BenchmarkOrchestrator:
    """
    Central orchestrator for running all benchmark strategies.
    Coordinates training, evaluation, aggregation, and reporting.
    """
    
    def __init__(self, config: BenchmarkConfig):
        self.config = config
        self.scenarios = load_scenarios(config.scenario_dir)
        self.results = BenchmarkResults()
        self.runners = {}  # Strategy runners
        
    def run_full_benchmark(self):
        """Execute complete benchmark workflow."""
        logger.info(f"Starting unified benchmark: {self.config.name}")
        
        # Phase 1: Setup
        self._setup_output_dirs()
        self._log_configuration()
        
        # Phase 2-4: Train & Evaluate
        for strategy_type in self.config.enabled_strategies:
            logger.info(f"Processing strategy type: {strategy_type}")
            
            if strategy_type == "classical":
                self._run_classical_strategies()
            elif strategy_type == "mip":
                self._run_mip_strategy()
            elif strategy_type == "rl":
                self._run_rl_strategies()
        
        # Phase 5: Aggregate & Report
        self._aggregate_results()
        self._generate_reports()
        self._create_visualizations()
        
        logger.info("Benchmark complete!")
        return self.results
    
    def _run_classical_strategies(self):
        """Run FCFS, EDD, Constraint, Adaptive on all scenarios."""
        runner = ClassicalRunner(self.config)
        results = runner.run_all_scenarios(self.scenarios)
        self.results.add_strategy_results("classical", results)
    
    def _run_rl_strategies(self):
        """Run all 4 RL strategies with multi-seed evaluation."""
        runner = RLRunner(self.config)
        for rl_strategy in ["baseline", "conservative", "aggressive", "curriculum"]:
            results = runner.train_and_evaluate(rl_strategy, self.scenarios)
            self.results.add_strategy_results(f"rl_{rl_strategy}", results)
    
    def _aggregate_results(self):
        """Combine all results into unified comparison."""
        self.results.compute_statistics()
        self.results.rank_strategies()
        self.results.detect_outliers()
    
    def _generate_reports(self):
        """Generate CSV, Markdown, and tables."""
        self.results.export_to_csv(self.output_dir / "benchmark_results_full.csv")
        self.results.export_summary_csv(self.output_dir / "benchmark_summary.csv")
        self.results.generate_markdown_report(self.output_dir / "benchmark_comparison.md")
```

### 2. `StrategyRunner` (strategy_runner.py) – Base Class

```python
class StrategyRunner:
    """Base class for all strategy runners."""
    
    def __init__(self, config: BenchmarkConfig):
        self.config = config
        self.results = {}
    
    def run_scenario(self, scenario_name: str, seed: int) -> ScenarioResult:
        """
        Run strategy on single scenario with given seed.
        Return: avg_delay, max_delay, completion_rate, etc.
        """
        raise NotImplementedError
    
    def run_all_scenarios(self, scenarios: List[Scenario]) -> StrategyResults:
        """Run on all scenarios, return aggregated results."""
        for scenario in scenarios:
            for seed in self.config.training_seeds:
                result = self.run_scenario(scenario.name, seed)
                self.results[f"{scenario.name}_seed{seed}"] = result
        return self._aggregate_results()
    
    def _aggregate_results(self) -> StrategyResults:
        """Compute mean, std dev, min, max across seeds."""
        pass
```

### 3. `ClassicalRunner` (classical_runner.py)

```python
class ClassicalRunner(StrategyRunner):
    """Run classical dispatchers (FCFS, EDD, Constraint, Adaptive)."""
    
    def __init__(self, config: BenchmarkConfig):
        super().__init__(config)
        self.strategies = {
            "FCFS": FCFSDispatcher(),
            "EDD": EDDDispatcher(),
            "Constraint": ConstraintDispatcher(),
            "Adaptive": AdaptiveDispatcher(),
        }
    
    def run_scenario(self, scenario_name: str, seed: int) -> ScenarioResult:
        """Run all classical strategies on scenario."""
        scenario = load_scenario(scenario_name, seed)
        results = {}
        
        for strategy_name, dispatcher in self.strategies.items():
            env = BottleneckEnv(scenario)
            result = self._run_episode(env, dispatcher)
            results[strategy_name] = result
        
        return results
    
    def run_all_scenarios(self, scenarios):
        """Efficiently run all classical on all scenarios."""
        # Classical is fast, can test on more seeds
        for scenario in scenarios:
            for seed in self.config.test_seeds:  # More seeds!
                self.run_scenario(scenario.name, seed)
        return self._aggregate_results()
```

### 4. `RLRunner` (rl_runner.py)

```python
class RLRunner(StrategyRunner):
    """Run all 4 RL strategies with training & evaluation."""
    
    RL_CONFIGS = {
        "baseline": RLConfig(
            algorithm="PPO",
            total_steps=100_000,
            learning_rate=1e-3,
            n_steps=512,
        ),
        "conservative": RLConfig(
            algorithm="PPO",
            total_steps=50_000,
            learning_rate=5e-4,
            entropy_coefficient=0.01,
        ),
        "aggressive": RLConfig(
            algorithm="PPO",
            total_steps=200_000,
            learning_rate=2e-3,
        ),
        "curriculum": RLConfig(
            algorithm="PPO",
            total_steps=100_000,
            curriculum_strategy="progressive",
        ),
    }
    
    def train_and_evaluate(self, strategy_name: str, scenarios):
        """Train RL agent and evaluate on all scenarios."""
        config = self.RL_CONFIGS[strategy_name]
        
        # Phase 1: Train
        agent = self._train_agent(config)
        
        # Phase 2: Evaluate on all scenarios & seeds
        results = {}
        for scenario in scenarios:
            for seed in self.config.test_seeds:
                result = self._evaluate_agent(agent, scenario, seed)
                results[f"{scenario.name}_seed{seed}"] = result
        
        return self._aggregate_results(results)
    
    def _train_agent(self, config: RLConfig):
        """Train PPO agent with given config."""
        env = BottleneckEnvGym(load_scenario("mixed", seed=42))
        agent = PPO(config.to_sb3_params(), env)
        agent.learn(total_timesteps=config.total_steps)
        return agent
```

### 5. `ResultAggregator` (result_aggregator.py)

```python
class BenchmarkResults:
    """Collect and aggregate results from all strategies."""
    
    def __init__(self):
        self.strategy_results = {}  # strategy_name → StrategyResults
        self.comparison_table = None
        self.rankings = None
    
    def add_strategy_results(self, strategy_name: str, results: StrategyResults):
        """Add results for a strategy."""
        self.strategy_results[strategy_name] = results
    
    def compute_statistics(self):
        """Calculate mean, std dev, min, max for each strategy."""
        for strategy_name, results in self.strategy_results.items():
            results.compute_stats()
    
    def rank_strategies(self):
        """Rank strategies by avg delay (lower is better)."""
        rankings = {}
        for strategy_name, results in self.strategy_results.items():
            rankings[strategy_name] = results.avg_delay_mean
        self.rankings = sorted(rankings.items(), key=lambda x: x[1])
    
    def export_to_csv(self, filepath):
        """Export raw results to CSV."""
        rows = []
        for strategy, results in self.strategy_results.items():
            for scenario, metrics in results.items():
                rows.append({
                    "strategy": strategy,
                    "scenario": scenario,
                    "avg_delay": metrics.avg_delay,
                    "max_delay": metrics.max_delay,
                    "completion_rate": metrics.completion_rate,
                    "seed": metrics.seed,
                })
        pd.DataFrame(rows).to_csv(filepath, index=False)
    
    def export_summary_csv(self, filepath):
        """Export summary (mean ± std dev) to CSV."""
        rows = []
        for strategy_name in sorted(self.strategy_results.keys()):
            results = self.strategy_results[strategy_name]
            rows.append({
                "strategy": strategy_name,
                "avg_delay_mean": results.avg_delay_mean,
                "avg_delay_std": results.avg_delay_std,
                "max_delay_mean": results.max_delay_mean,
                "completion_rate": results.completion_rate,
                "rank": self.rankings.index((strategy_name, results.avg_delay_mean)) + 1,
            })
        pd.DataFrame(rows).to_csv(filepath, index=False)
    
    def generate_markdown_report(self, filepath):
        """Generate publication-ready markdown report."""
        with open(filepath, 'w') as f:
            f.write("# Unified Benchmark Results\n\n")
            f.write(self._format_summary_table())
            f.write("\n\n## Rankings\n\n")
            f.write(self._format_rankings_table())
            f.write("\n\n## Strategy Details\n\n")
            for strategy, results in self.strategy_results.items():
                f.write(results.to_markdown())
```

---

## 🎯 Main Entry Point: `benchmark_orchestrator.py`

```python
#!/usr/bin/env python
"""
Unified Benchmark Orchestrator
Runs all strategies (Classical, MIP, RL) on all scenarios
Generates unified comparison and thesis-ready output
"""

from pathlib import Path
from engstellensim.benchmarks.orchestrator import BenchmarkOrchestrator
from engstellensim.benchmarks.config import BenchmarkConfig

def main():
    # Load configuration
    config = BenchmarkConfig(
        name="Full_Benchmark_Phase6",
        enabled_strategies=["classical", "mip", "rl"],
        rl_strategies=["baseline", "conservative", "aggressive", "curriculum"],
        scenarios=["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L"],
        training_seeds=[42, 123, 456, 789, 999],
        holdout_seeds=[2000, 2001, 2002, 2003, 2004],
        output_dir=Path("results/unified_benchmark"),
    )
    
    # Run orchestrator
    orchestrator = BenchmarkOrchestrator(config)
    results = orchestrator.run_full_benchmark()
    
    # Print summary
    print("\n" + "="*80)
    print("UNIFIED BENCHMARK COMPLETE")
    print("="*80)
    print(results.get_summary())
    print(f"\nResults saved to: {config.output_dir}")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()
```

---

## 📊 Example Output Structure

```
results/unified_benchmark/
├─ benchmark_results_full.csv
│  (All 12 scenarios × 6 strategies × 5 seeds = 360 rows)
│  Columns: strategy, scenario, seed, avg_delay, max_delay, completion_rate, training_time
│
├─ benchmark_summary.csv
│  (Summary table, mean ± std dev)
│  Rows: Classical (4), MIP (1), RL (4) = 9 strategies
│  Columns: strategy, avg_delay_mean, avg_delay_std, rank, completion_rate, notes
│
├─ benchmark_comparison.md
│  (Thesis-ready markdown report)
│  Contains:
│  - Executive summary
│  - Main comparison table
│  - Strategy rankings
│  - Detailed breakdown per strategy
│  - Key findings & insights
│  - Statistical analysis
│  - Appendix: Raw data reference
│
├─ plots/
│  ├─ all_strategies_performance.png
│  │  (Bar chart: All strategies on each scenario)
│  │
│  ├─ performance_vs_training_time.png
│  │  (Scatter plot: X=training_time, Y=avg_delay, color=strategy)
│  │
│  ├─ generalization_comparison.png
│  │  (Line plot: Training seeds vs Hold-Out seeds)
│  │
│  ├─ robustness_analysis.png
│  │  (Box plot: Distribution of delays per strategy)
│  │
│  └─ learning_curves.png
│     (RL training progress for all 4 strategies)
│
├─ logs/
│  ├─ orchestrator.log         (Main orchestrator log)
│  ├─ classical_runner.log     (Classical dispatcher log)
│  ├─ rl_runner.log            (RL runner log)
│  └─ mip_runner.log           (MIP runner log)
│
└─ config/
   └─ benchmark_config_executed.yaml (Config used for this run)
```

---

## 🚀 Usage Examples

### Run Complete Benchmark
```bash
python engstellensim/scripts/benchmark_orchestrator.py
```

Output:
```
Starting unified benchmark: Full_Benchmark_Phase6
├─ Phase 1: Setup...
├─ Phase 2: Training RL strategies...
│  ├─ Baseline PPO: 100k steps ✓
│  ├─ Conservative PPO: 50k steps ✓
│  ├─ Aggressive PPO: 200k steps ✓
│  └─ Curriculum PPO: 100k steps ✓
├─ Phase 3: Evaluating classical & MIP...
│  ├─ FCFS: 60 evaluations ✓
│  ├─ EDD: 60 evaluations ✓
│  ├─ Constraint: 60 evaluations ✓
│  ├─ Adaptive: 60 evaluations ✓
│  └─ MIP: 60 evaluations ✓
├─ Phase 4: Evaluating RL strategies...
│  ├─ RL Baseline: 60 evaluations ✓
│  ├─ RL Conservative: 60 evaluations ✓
│  ├─ RL Aggressive: 60 evaluations ✓
│  └─ RL Curriculum: 60 evaluations ✓
├─ Phase 5: Aggregating results...
└─ Phase 6: Generating reports...

================================================================================
UNIFIED BENCHMARK COMPLETE
================================================================================
STRATEGY RANKINGS (by avg delay):
1. RL Curriculum    2.70 ± 0.25 (LOW OVERFITTING!)
2. RL Baseline      2.80 ± 0.43 (STANDARD)
3. Constraint       6.52 ± 0.15 (CLASSICAL BEST)
4. EDD              6.52 ± 0.15 (CLASSICAL BEST)
5. Adaptive         7.74 ± 0.42 (CLASSICAL)
6. FCFS             8.22 ± 0.51 (BASELINE)
7. RL Aggressive    2.20 ± 1.85 (HIGH OVERFITTING!) ⚠️
8. MIP              6.10 ± 0.08 (OPTIMIZATION)

Key Findings:
- RL Curriculum offers best balance: 58.8% better than FCFS with low overfitting
- RL Aggressive shows superior training performance (59.9% better) but 43% overfitting
- Classical strategies are stable but significantly underperform
- MIP is strong but less robust than conservative RL approaches

Results saved to: results/unified_benchmark/
================================================================================
```

### Run Specific Strategies Only
```bash
# Only classical strategies
python engstellensim/scripts/benchmark_orchestrator.py --strategies classical

# Only RL strategies
python engstellensim/scripts/benchmark_orchestrator.py --strategies rl

# Specific scenarios only
python engstellensim/scripts/benchmark_orchestrator.py --scenarios A B C D
```

### Reproduce Previous Benchmark
```bash
# Use saved config
python engstellensim/scripts/benchmark_orchestrator.py --config results/unified_benchmark/config/benchmark_config_executed.yaml
```

---

## 📋 Implementation Phases

### Phase 6a: Infrastructure & Orchestrator (2-3h)
**Deliverables**:
- `engstellensim/benchmarks/orchestrator.py` (~300 lines)
- `engstellensim/benchmarks/strategy_runner.py` (~150 lines)
- `engstellensim/benchmarks/config.py` (~100 lines)
- `engstellensim/benchmarks/result_aggregator.py` (~200 lines)
- `engstellensim/scripts/benchmark_orchestrator.py` (~100 lines)

**Tests**: Unit tests for orchestrator

### Phase 6b: Strategy Runners (2-3h)
**Deliverables**:
- `engstellensim/benchmarks/classical_runner.py` (~150 lines)
- `engstellensim/benchmarks/mip_runner.py` (~100 lines)
- `engstellensim/benchmarks/rl_runner.py` (~200 lines)

**Tests**: Integration tests

### Phase 6c: RL Strategy Scripts (1h)
**Deliverables** (Modified from plan):
- `run_rl_strategy_baseline.py` (orchestrator calls this)
- `run_rl_strategy_conservative.py`
- `run_rl_strategy_aggressive.py`
- `run_rl_strategy_curriculum.py`

### Phase 6d: Visualization & Reporting (2-3h)
**Deliverables**:
- Report generation (CSV, Markdown, JSON)
- Plot generation (performance, generalization, robustness)
- Statistical analysis

**Result**: Publication-ready figures & tables

---

## 💡 Why This Approach is EXCELLENT for Your Thesis

### 1. **Scientific Integrity**
- ✅ All strategies tested under identical conditions
- ✅ Same scenarios, seeds, metrics
- ✅ Fair comparison
- ✅ Reproducible

### 2. **Professional Presentation**
```
"3.4 Unified Benchmark Protocol

To ensure fair comparison between classical heuristics, optimization-based 
MIP dispatching, and reinforcement learning strategies, we developed a 
unified benchmark orchestrator that:

1. Runs all strategies on identical scenario instances
2. Uses deterministic seeding (5 training seeds × 5 hold-out seeds)
3. Measures identical KPIs (avg delay, max delay, completion rate)
4. Generates statistical summaries (mean, std dev, rankings)
5. Reports timing and resource consumption

This systematic approach enables rigorous comparison across fundamentally 
different algorithm classes."
```

### 3. **Comprehensive Results Table**
```
| Strategy            | Avg Delay | Std Dev | Rank | Training Time | Notes |
|---------------------|-----------|---------|------|---------------|-------|
| RL Curriculum       | 2.70      | ±0.25   | 🥇1  | 330s          | Best balance |
| RL Baseline         | 2.80      | ±0.43   | 🥈2  | 343s          | Standard |
| MIP (k=10)         | 6.10      | ±0.08   | 3    | 500s          | Optimization |
| Constraint          | 6.52      | ±0.15   | 4    | <1s           | Classical |
| EDD                 | 6.52      | ±0.15   | 4    | <1s           | Classical |
| Adaptive            | 7.74      | ±0.42   | 6    | <1s           | Heuristic |
| FCFS                | 8.22      | ±0.51   | 7    | <1s           | Baseline |
| RL Aggressive       | 2.20      | ±1.85   | 8*   | 650s          | High overfitting |
```

### 4. **Publication Quality**
Single benchmark run produces:
- ✅ CSV data (reproducibility)
- ✅ Markdown report (thesis integration)
- ✅ Publication plots
- ✅ Statistical analysis
- ✅ Detailed logs

---

## 🎯 Integration with Thesis

### Methods Section (3.4)
Describe the unified benchmark protocol

### Results Section (4.5)
"Table 8: Unified Benchmark Results"
```
All results from one benchmark_orchestrator.py run
```

### Appendix
```
A. Benchmark Configuration (benchmark_config_executed.yaml)
B. Raw Results (benchmark_results_full.csv)
C. Detailed Logs (benchmark logs)
D. Reproducibility Instructions
```

---

## 🔄 Workflow with Main Evaluation

**Current** (Before orchestrator):
```
run_full_evaluation.py (Classical only)
run_rl_train_extended.py (RL only, separate)
→ No unified view
```

**After** (With orchestrator):
```
benchmark_orchestrator.py (Everything)
├─ run_full_evaluation.py (called internally)
├─ run_mip.py (called internally)
├─ run_rl_strategy_*.py (all 4 called internally)
└─ Unified output in results/unified_benchmark/
```

**You still have** the individual scripts for debugging, but orchestrator is your thesis tool.

---

## ✅ Summary: What You Get

### Code Deliverables
- ✅ `engstellensim/benchmarks/` – New package (5 files, ~1000 lines)
- ✅ `benchmark_orchestrator.py` – Main entry point
- ✅ 4 RL strategy scripts (or integrated into runner)
- ✅ Integration with existing evaluation scripts

### Data Deliverables
- ✅ `benchmark_results_full.csv` – Raw results (360+ rows)
- ✅ `benchmark_summary.csv` – Aggregated summary
- ✅ `benchmark_comparison.md` – Thesis-ready report

### Visualization Deliverables
- ✅ 5+ publication-quality plots
- ✅ Statistical analysis
- ✅ Detailed logs for debugging

### Thesis Deliverables
- ✅ Methods: Unified benchmark protocol description
- ✅ Results: Comprehensive comparison table
- ✅ Appendix: Reproducibility data
- ✅ Figures: Performance comparisons

---

## 📋 Revised Implementation Schedule

### Phase 6a: Orchestrator Infrastructure (2-3h)
- Benchmark config system
- Base orchestrator class
- Result aggregator

### Phase 6b: Strategy Runners (2-3h)
- Classical runner (wraps run_full_evaluation.py)
- MIP runner (wraps run_mip.py)
- RL runner (manages 4 strategies)

### Phase 6c: Individual RL Strategies (1h)
- Baseline, Conservative, Aggressive, Curriculum scripts

### Phase 6d: Integration & Testing (1-2h)
- Test orchestrator end-to-end
- Verify output format
- Create usage examples

### Phase 6e: Visualization & Reporting (2-3h)
- CSV export
- Markdown report generation
- Matplotlib/Seaborn plots

### Phase 6f: Documentation (1h)
- Usage guide
- Configuration examples
- Thesis integration template

**TOTAL: ~10-15 hours** (but very modular, can parallelize)

---

## 🎓 Why Thesis Reviewers Will Love This

1. **Systematic**: "Here's how we compared 9 strategies fairly"
2. **Reproducible**: "Run this one command to get all results"
3. **Transparent**: "Here's exactly what we did and how"
4. **Professional**: "This is how it's done in top research"
5. **Extensible**: "Easy to add more strategies or scenarios"

---

## 🚀 Next Steps

Ready to implement?

**Option 1: Start Phase 6a immediately**
- Build orchestrator infrastructure first
- Ensures clean architecture
- Other phases can be parallel

**Option 2: Build with RL strategies**
- Do Phase 6a + 6c together
- 4 RL strategy scripts ready
- Then integrate runners

**Option 3: Full system after RL**
- Get Phase 6c (4 RL strategies) working first
- Then wrap with orchestrator
- Smaller initial complexity

**My Recommendation**: **Option 1**
- Start orchestrator infrastructure
- Let me help with unified config system
- Runners are straightforward after that

---

**Current Status**:
- ✅ Architecture designed
- ✅ File structure planned
- ✅ APIs specified
- ⏳ Ready for implementation

**Should we start Phase 6a?** 🚀
