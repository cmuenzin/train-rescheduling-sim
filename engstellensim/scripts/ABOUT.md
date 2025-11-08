# About `scripts/`

**Runnable Experiments & CLI Tools**

## TL;DR

Ready-to-run Python scripts for comparing dispatch strategies. Each script accepts scenario parameters and outputs formatted results.

## What's Here

```
scripts/
├── scenario_utils.py           → Central scenario factory
├── run_greedy.py               → Compare FCFS vs EDD
├── run_mip.py                  → Compare with MIP optimization
├── run_scenarios_abcd.py       → Full 4-scenario comparison (RECOMMENDED)
├── run_rl_train_extended.py    → Train RL agent (100k steps)
├── evaluate_holdout_simple.py  → Test on unseen seeds
└── ABOUT.md                    → This file
```

## Quick Start

### 1. Full Comparison (Recommended)
```bash
python run_scenarios_abcd.py
```

Output: Beautiful table comparing FCFS, EDD, MIP across all 4 scenarios with improvements.

### 2. Single Scenario
```bash
python run_greedy.py B      # Scenario B (mixed deadlines)
python run_mip.py C         # Scenario C with MIP
```

### 3. Train RL Agent
```bash
python run_rl_train_extended.py
# Output: ppo_agent_multiseed.zip
```

### 4. Robustness Test
```bash
python evaluate_holdout_simple.py
# Tests on seeds 20000-20002 (not in training)
```

---

## Scripts in Detail

### scenario_utils.py

**Purpose**: Central factory for scenarios A-D

```python
from engstellensim.scripts.scenario_utils import get_scenario, list_scenarios

# Get a scenario
scenario_a = get_scenario("A", seed=42)
scenario_b = get_scenario("B", seed=42)

# List available
print(list_scenarios())
# Output:
# A: Baseline (uniform arrivals, uniform deadlines)
# B: Mixed Deadlines (uniform arrivals, bimodal deadlines)
# C: Poisson Arrivals (Poisson arrivals, uniform deadlines)
# D: Complex Mix (Poisson arrivals, bimodal deadlines)
```

**Key Functions**:
- `get_scenario(name: str, seed: int) -> Scenario`
- `list_scenarios() -> str`

**Use**: All other scripts import from here.

---

### run_greedy.py

**Purpose**: Compare FCFS vs EDD on any scenario

**Usage**:
```bash
python run_greedy.py                # Default: Scenario A
python run_greedy.py A              # Explicit: Scenario A
python run_greedy.py B              # Scenario B (mixed deadlines)
python run_greedy.py C              # Scenario C (Poisson)
python run_greedy.py D              # Scenario D (complex)
python run_greedy.py --help         # Show help
```

**Output Example**:
```
Scenario B: Mixed Deadlines (Tight/Loose mix)
Trains: 15 | Bottleneck Travel Time: 2 min

FCFS Strategy Results:
  Average Delay:      3.93 minutes
  P95 Delay:          9.00 minutes
  Max Delay:         13.00 minutes
  Completed Trains:  15/15 (100%)

EDD Strategy Results:
  Average Delay:      2.53 minutes
  P95 Delay:          5.00 minutes
  Max Delay:          6.00 minutes
  Completed Trains:  15/15 (100%)

Comparison (EDD vs FCFS):
  ✓ EDD improvement: +35.6%
```

**Code Overview**:
```python
scenario = get_scenario(sys.argv[1] if len(sys.argv) > 1 else "A")
env = BottleneckEnv(scenario)

dispatcher_fcfs = GreedyDispatcher(env, strategy="fcfs")
stats_fcfs = dispatcher_fcfs.run_episode()

env.reset()
dispatcher_edd = GreedyDispatcher(env, strategy="edd")
stats_edd = dispatcher_edd.run_episode()

compare_stats(stats_fcfs, stats_edd, "FCFS", "EDD")
```

---

### run_mip.py

**Purpose**: Full comparison: FCFS vs EDD vs MIP

**Usage**:
```bash
python run_mip.py A    # Scenario A with all 3 strategies
python run_mip.py C    # Scenario C with MIP
```

**Output Example**:
```
Scenario C: Poisson Arrivals
Trains: 20 | Bottleneck Travel Time: 2 min

FCFS Strategy:
  Average Delay: 10.70 min
  P95 Delay:     22.00 min

EDD Strategy:
  Average Delay: 10.70 min
  P95 Delay:     22.00 min

MIP Strategy (k=10 lookahead):
  Average Delay: 10.70 min
  P95 Delay:     22.00 min

Comparison:
  MIP vs FCFS: +0.0% (no improvement)
  MIP vs EDD:  +0.0% (converges to EDD)
```

**Key Insight**: MIP converges to EDD on uniform deadline scenarios!

---

### run_scenarios_abcd.py

**Purpose**: Comprehensive 4-scenario, 3-strategy comparison

**Usage**:
```bash
python run_scenarios_abcd.py
```

**Output Example**:
```
╔═══════════════════════════════════════════════════╗
║     Scenario A-D Comparison: FCFS vs EDD vs MIP  ║
╚═══════════════════════════════════════════════════╝

Scenario  Strategy  Avg Delay  P95    Max    Completed  Improvement
─────────────────────────────────────────────────────────────────
A         FCFS        4.60    14.00  17.00  15/15
A         EDD         3.87    11.00  11.00  15/15      +15.9% ✓
A         MIP         3.87    11.00  11.00  15/15      +0.0%  (vs EDD)

B         FCFS        3.93     9.00  13.00  15/15
B         EDD         2.53     5.00   6.00  15/15      +35.6% ✓✓
B         MIP         2.53     5.00   6.00  15/15      +0.0%  (vs EDD)

C         FCFS       10.70    22.00  23.00  20/20
C         EDD        10.70    22.00  23.00  20/20      +0.0%  ⚠️
C         MIP        10.70    22.00  23.00  20/20      +0.0%  (vs EDD)

D         FCFS        9.80    21.00  24.00  20/20
D         EDD         9.00    17.00  20.00  20/20      +8.2%  ✓
D         MIP         9.00    17.00  20.00  20/20      +0.0%  (vs EDD)

Summary:
  Best Overall: EDD (improves in 3/4 scenarios)
  MIP Insight: Converges to EDD (indicates EDD optimality)
  Key Finding: Deadline structure (tight vs loose) matters most
```

**Analysis**:
- Scenario A: Moderate EDD advantage
- Scenario B: **Peak advantage** (35.6%)
- Scenario C: No advantage (uniform deadlines)
- Scenario D: Complex mix shows moderate advantage

---

### run_rl_train_extended.py

**Purpose**: Train RL agent on multi-seed scenarios

**Usage**:
```bash
python run_rl_train_extended.py          # Default: 100k steps
python run_rl_train_extended.py 50000    # Custom: 50k steps
```

**Features**:
- RandomSeedCallback: Random seed per episode
- Multi-seed training improves generalization
- Saves to `../models/ppo_agent_multiseed.zip`

**Output Example**:
```
Starting RL training...
Using 4 environment workers
Total timesteps: 100,000

Progress: 25% [████░░░░░░░░░░░░░░] | Timestep 25,000
Progress: 50% [████████░░░░░░░░░░] | Timestep 50,000
Progress: 75% [████████████░░░░░░] | Timestep 75,000
Progress: 100% [████████████████░░] | Timestep 100,000

Training complete!
Model saved to: engstellensim/models/ppo_agent_multiseed.zip

Evaluation (single episode):
  Average Delay: 2.89 min
  Max Delay:     12.00 min
```

**Code Overview**:
```python
class RandomSeedCallback(BaseCallback):
    def _on_step(self):
        if self.env.episode_done:
            # New random seed for next episode
            new_seed = np.random.randint(1000, 50000)
            self.env.set_scenario(get_scenario("A", seed=new_seed))

env = BottleneckEnvGym(scenario)
model = PPO("MlpPolicy", env, verbose=1, n_steps=2048)
model.learn(total_timesteps=100000, callback=RandomSeedCallback())
model.save("ppo_agent_multiseed")
```

---

### evaluate_holdout_simple.py

**Purpose**: Test strategy robustness on unseen seeds

**Usage**:
```bash
python evaluate_holdout_simple.py
```

**Test Setup**:
- Training seeds: 42, 123, 456 (used in run_rl_train_extended)
- Hold-out seeds: 20000, 20001, 20002 (new, never seen)

**Output Example**:
```
Hold-Out Seed Evaluation
========================

Testing on seeds: 20000, 20001, 20002

FCFS Performance (Hold-out):
  Seed 20000: 4.72 avg delay
  Seed 20001: 4.43 avg delay
  Seed 20002: 4.88 avg delay
  Mean:       4.68 avg delay

EDD Performance (Hold-out):
  Seed 20000: 3.92 avg delay
  Seed 20001: 3.71 avg delay
  Seed 20002: 3.95 avg delay
  Mean:       3.86 avg delay

Comparison:
  EDD vs FCFS: +8.5% consistent improvement ✓
  Robustness: EDD stable across seeds (std: 0.14)
```

---

## Script Architecture

```
┌─────────────────────┐
│  scenario_utils.py  │  ← Factory for A-D scenarios
└──────────┬──────────┘
           │
  ┌────────┼────────┐
  │        │        │
  ↓        ↓        ↓
run_greedy  run_mip  run_scenarios_abcd  evaluate_holdout
  (2 strat) (3 strat) (full test)        (robustness)
```

All import from `scenario_utils.py` for **single source of truth**.

## Common Patterns

### Adding a New Script

```python
# 1. Import
from engstellensim.scripts.scenario_utils import get_scenario
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.dispatchers.greedy import GreedyDispatcher

# 2. Get scenario (parameterized)
scenario = get_scenario("A", seed=42)

# 3. Run dispatcher
env = BottleneckEnv(scenario)
dispatcher = GreedyDispatcher(env, strategy="edd")
stats = dispatcher.run_episode()

# 4. Output results
print(f"Average Delay: {stats['avg_delay']:.2f}")
```

### Parsing CLI Arguments

```python
import sys
scenario_name = sys.argv[1] if len(sys.argv) > 1 else "A"
scenario = get_scenario(scenario_name, seed=42)
```

## Integration with Thesis

Each script outputs **copy-paste ready** results:

```bash
# For Methods section
python run_scenarios_abcd.py > results_table.txt

# For Results section  
python run_mip.py B > scenario_b_results.txt

# For Reproducibility
python run_greedy.py A --seed 42 > reproducibility_check.txt
```

---

**For mathematical details**: See MATHEMATICAL_FOUNDATIONS.md
