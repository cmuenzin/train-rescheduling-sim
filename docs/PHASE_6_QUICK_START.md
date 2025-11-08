# Phase 6: Implementation Quick Start
**Branch**: `feature/rl-comparison`  
**Status**: ✅ Ready to Start  
**Total Time**: ~12-15 hours (realistic)

---

## 📋 What We're Building

### Goal
**One command to run ALL benchmarks** (Classical + MIP + 4 RL strategies):

```bash
python engstellensim/scripts/benchmark_orchestrator.py
```

**Output**: Thesis-ready comparison with all strategies ranked fairly

### Before vs After

```
BEFORE:
❌ run_full_evaluation.py (classical only)
❌ run_rl_train_extended.py (RL separate)
❌ run_mip.py (MIP separate)
→ Hard to compare fairly
→ No unified results

AFTER:
✅ benchmark_orchestrator.py (EVERYTHING)
✅ One entry point
✅ Fair comparison
✅ Unified thesis table
✅ Publication plots
✅ Complete statistics
```

---

## 🚀 7-Phase Implementation Roadmap

### Phase 6a: Infrastructure (2-3h) ← **START HERE**
**What**: Build foundation classes

**Create 3 files**:
1. `engstellensim/rl/rl_config.py` (50 lines)
   - Config dataclass for RL hyperparameters

2. `engstellensim/rl/rl_trainer.py` (200 lines)
   - Generic training class
   - Multi-seed support
   - Model saving

3. `engstellensim/benchmarks/config.py` (100 lines)
   - Benchmark configuration
   - Strategy selection
   - Output paths

**Effort**: Straightforward dataclasses + utility functions  
**Tests**: 5-10 unit tests  
**Output**: Reusable framework

---

### Phase 6b: Runners (2-3h)
**What**: Create runner for each strategy type

**Create 4 files**:
1. `engstellensim/benchmarks/strategy_runner.py` (150 lines)
   - Base class for all runners

2. `engstellensim/benchmarks/classical_runner.py` (150 lines)
   - Run FCFS, EDD, Constraint, Adaptive

3. `engstellensim/benchmarks/mip_runner.py` (100 lines)
   - Run MIP dispatcher

4. `engstellensim/benchmarks/rl_runner.py` (200 lines)
   - Orchestrate 4 RL strategies

**Effort**: Mostly wrapping existing code  
**Tests**: Integration tests  
**Output**: Modular strategy execution

---

### Phase 6c: RL Scripts (1-2h)
**What**: 4 RL training scripts (can run standalone or via orchestrator)

**Create 4 files** (copy & modify existing):
1. `run_rl_strategy_baseline.py`
   - 100k steps, LR=1e-3

2. `run_rl_strategy_conservative.py`
   - 50k steps, LR=5e-4, entropy=0.01

3. `run_rl_strategy_aggressive.py`
   - 200k steps, LR=2e-3

4. `run_rl_strategy_curriculum.py`
   - 100k steps, progressive difficulty

**Effort**: Copy/paste with config changes  
**Tests**: Each runs to completion  
**Output**: 4 trained models

---

### Phase 6d: Aggregation (1-2h)
**What**: Collect & analyze results from all runners

**Create 1 file**:
- `engstellensim/benchmarks/result_aggregator.py` (200 lines)
  - Collect results from all strategies
  - Compute statistics (mean, std, rank)
  - Export-ready data

**Effort**: Data wrangling + statistics  
**Tests**: Stats correctness  
**Output**: Unified results object

---

### Phase 6e: Orchestrator (1-2h)
**What**: Main coordinator that runs everything

**Create 2 files**:
1. `engstellensim/benchmarks/orchestrator.py` (300 lines)
   - Main orchestration logic
   - Phase management
   - Error handling
   - Logging

2. `engstellensim/scripts/benchmark_orchestrator.py` (100 lines)
   - CLI entry point
   - Usage examples
   - Results summary

**Effort**: Gluing pieces together  
**Tests**: End-to-end  
**Output**: Working benchmark system

---

### Phase 6f: Reporting (2-3h)
**What**: Generate outputs (CSV, Markdown, plots)

**Create 2 files**:
1. `engstellensim/benchmarks/reporter.py` (200 lines)
   - Export CSV (full + summary)
   - Generate Markdown report
   - Statistics table

2. `engstellensim/benchmarks/visualizer.py` (200 lines)
   - Create plots (matplotlib/seaborn)
   - Performance comparisons
   - Generalization analysis
   - Robustness charts

**Effort**: Plotting + formatting  
**Tests**: Output sanity checks  
**Output**: Publication-ready figures & tables

---

### Phase 6g: Documentation (1h)
**What**: Usage guide + thesis integration template

**Create/Update**:
1. `docs/BENCHMARK_ORCHESTRATOR_USAGE.md`
   - How to run
   - Configuration examples
   - Output interpretation

2. `docs/THESIS_INTEGRATION_GUIDE.md`
   - Methods section template
   - Results section template
   - Figure captions
   - How to cite

**Effort**: Writing documentation  
**Tests**: N/A  
**Output**: Ready for thesis integration

---

## 📊 Time & Complexity Summary

| Phase | What | Time | Complexity | Start? |
|-------|------|------|-----------|--------|
| 6a | Infrastructure | 2-3h | Low | ✅ NOW |
| 6b | Runners | 2-3h | Low-Medium | After 6a |
| 6c | RL Scripts | 1-2h | Low | Parallel |
| 6d | Aggregation | 1-2h | Medium | After 6c |
| 6e | Orchestrator | 1-2h | Medium | After 6d |
| 6f | Reporting | 2-3h | Medium | Parallel |
| 6g | Docs | 1h | Low | Last |
| **TOTAL** | **Complete System** | **~12-15h** | **Manageable** | ✅ Ready |

---

## 🎯 Concrete Starting Point: Phase 6a

### Step 1: Create directory
```bash
mkdir -p engstellensim/rl
mkdir -p engstellensim/benchmarks
touch engstellensim/rl/__init__.py
touch engstellensim/benchmarks/__init__.py
```

### Step 2: Create `engstellensim/rl/rl_config.py`
```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class RLConfig:
    """Configuration for RL training strategy."""
    
    algorithm: str  # "PPO", "DQN"
    total_steps: int  # Training steps
    learning_rate: float  # LR
    n_steps: int  # Batch size
    batch_size: int  # Mini-batch
    n_epochs: int  # Training epochs
    entropy_coefficient: float = 0.0  # Exploration bonus
    gamma: float = 0.99  # Discount factor
    curriculum_strategy: Optional[str] = None  # None, "progressive"
    name: str = "baseline"  # Strategy name
    
    def validate(self):
        """Validate configuration."""
        assert self.algorithm in ["PPO", "DQN"]
        assert self.total_steps > 0
        assert self.learning_rate > 0
        assert 0 <= self.entropy_coefficient
        assert 0 <= self.gamma <= 1
```

### Step 3: Create `engstellensim/rl/rl_trainer.py`
```python
from stable_baselines3 import PPO
from engstellensim.env.env_wrapper import BottleneckEnvGym
from engstellensim.config.scenario_loader import YAMLScenarioLoader

class RLTrainer:
    """Generic RL trainer supporting multiple seeds and strategies."""
    
    def __init__(self, config: RLConfig, scenario_dir: str):
        self.config = config
        self.loader = YAMLScenarioLoader(scenario_dir)
        self.agent = None
        
    def train(self, seeds: List[int]) -> PPO:
        """Train agent on multiple seeds."""
        for seed in seeds:
            scenario = self.loader.load_scenario("mixed", seed=seed)
            env = BottleneckEnvGym(scenario)
            
            if self.agent is None:
                self.agent = PPO(
                    policy="MlpPolicy",
                    env=env,
                    learning_rate=self.config.learning_rate,
                    n_steps=self.config.n_steps,
                    batch_size=self.config.batch_size,
                    n_epochs=self.config.n_epochs,
                )
            
            self.agent.learn(total_timesteps=self.config.total_steps)
        
        return self.agent
```

### Step 4: Create `engstellensim/benchmarks/config.py`
```python
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

@dataclass
class BenchmarkConfig:
    """Configuration for unified benchmark."""
    
    name: str  # Benchmark name
    enabled_strategies: List[str] = field(
        default_factory=lambda: ["classical", "mip", "rl"]
    )
    rl_strategies: List[str] = field(
        default_factory=lambda: ["baseline", "conservative", "aggressive", "curriculum"]
    )
    scenarios: List[str] = field(
        default_factory=lambda: ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L"]
    )
    training_seeds: List[int] = field(
        default_factory=lambda: [42, 123, 456, 789, 999]
    )
    holdout_seeds: List[int] = field(
        default_factory=lambda: [2000, 2001, 2002, 2003, 2004]
    )
    output_dir: Path = Path("results/unified_benchmark")
    
    def validate(self):
        """Validate configuration."""
        assert len(self.scenarios) > 0
        assert len(self.training_seeds) > 0
        assert self.output_dir.parent.exists()
```

---

## 💼 What Each Phase Delivers

| Phase | Deliverable | For Thesis | For Code |
|-------|-------------|-----------|---------|
| 6a | Framework | Foundation | Configs, base classes |
| 6b | Runners | Modular execution | 4 runner types |
| 6c | Models | Training data | 4 trained agents |
| 6d | Aggregation | Result data | Statistics |
| 6e | Orchestrator | Single entry point | benchmark_orchestrator.py |
| 6f | Reports | Figures & tables | CSV + Markdown + plots |
| 6g | Docs | Integration guide | Usage guide |

---

## 📈 Expected Output After All Phases

```
results/unified_benchmark/
├─ benchmark_results_full.csv        (360+ rows)
├─ benchmark_summary.csv             (9 strategies)
├─ benchmark_comparison.md           (500+ lines, thesis-ready)
├─ plots/
│  ├─ all_strategies_performance.png
│  ├─ performance_vs_training_time.png
│  ├─ generalization_comparison.png
│  ├─ robustness_analysis.png
│  └─ learning_curves.png
├─ logs/
│  ├─ orchestrator.log
│  ├─ classical_runner.log
│  ├─ rl_runner.log
│  └─ mip_runner.log
└─ config/
   └─ benchmark_config_executed.yaml
```

---

## 🎓 Thesis Value

### Methods Section
"We developed a unified benchmark orchestrator that systematically compares all strategies under identical conditions..."

### Results Section
"Table 8: Unified Benchmark Results"
[All results from one run]

### Appendix
"A.1 Benchmark Configuration"
"A.2 Raw Results"
"A.3 Detailed Logs"

---

## ⏱️ Realistic Schedule

**If Starting Today:**

- **Today**: Phase 6a (2-3h) – Infrastructure
- **Tomorrow**: Phase 6b-6c (3-4h) – Runners + RL scripts  
  - *RL training starts in background*
- **Day 3**: Finish while training completes (2-3h)
  - Phase 6d-6e (Aggregation + Orchestrator)
- **Day 4**: Phase 6f-6g (2-3h)
  - Reporting + Documentation
- **Result**: Complete system by end of day 4

**Total**: 4 days, ~12-15 hours of actual work

---

## 🚀 Ready to Start?

### YES → Let's Go!
Start with Phase 6a right now:
1. Create the 3 files
2. Write the code (I'll help!)
3. Test with simple examples
4. Move to Phase 6b

### QUESTIONS? 
- Ask anything about architecture
- Clarify any component
- Discuss timeline adjustments

### NOT YET?
- Branch is safe
- Plan is documented
- Come back whenever ready

---

## 📚 Read These First

1. **MASTER_PLAN_PHASE_6_COMPLETE.md** (this plan overview)
2. **UNIFIED_BENCHMARK_ORCHESTRATOR_PLAN.md** (detailed architecture)
3. **RL_COMPARISON_PLAN.md** (4 RL strategies)

Then you're ready to implement!

---

**Current Status**: ✅ **READY FOR PHASE 6a**  
**Next Action**: Choose to start or ask questions  
**Recommendation**: Start Phase 6a tonight, Phase 6b tomorrow

What do you say? Ready? 🚀
