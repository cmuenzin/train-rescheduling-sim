# About `engstellensim/`

**The Core Simulation Package**

## TL;DR

Python package for simulating railway bottleneck dispatch. Contains the environment, strategies, and evaluation logic for comparing dispatch algorithms.

## What's Here

```
engstellensim/
├── env/              → Core simulator (BottleneckEnv)
├── dispatchers/      → Dispatch algorithms (FCFS, EDD, MIP, RL)
├── evaluation/       → KPI & metrics calculation
├── scripts/          → Runnable experiments
├── tests/            → Unit tests
├── configs/          → Configuration files (scenarios)
├── models/           → Trained RL models
└── __init__.py       → Package marker
```

## ELI5 Explanation

Imagine a train station with a single-track bottleneck (bridge). 15-20 trains want to cross. Each has:
- A scheduled time (deadline)
- A current position (waiting or not yet arrived)

The **dispatcher** (an algorithm) decides **which train goes next**. We compare 4 strategies:
- **FCFS**: "First in line goes first" (fairness)
- **EDD**: "Train with earliest deadline goes first" (urgency)
- **MIP**: "Optimal decision using math" (optimization)
- **RL**: "Trained AI agent" (machine learning)

We test each on different scenarios and measure **how late trains arrive**.

## Key Files

### Environment
- **`env/core_env.py`** - Main simulator (BottleneckEnv)
  - Manages train lifecycle, timing, state
  - Computes delays and KPIs
- **`env/scenario.py`** - Train/Bottleneck definition
  - 4 scenario generators (A-D)
- **`env/env_wrapper.py`** - Gymnasium interface for RL

### Strategies
- **`dispatchers/greedy.py`** - FCFS & EDD heuristics
- **`dispatchers/mip_dispatcher.py`** - OR-Tools optimizer
- **`dispatchers/rl_agent.py`** - PPO training wrapper

### Evaluation
- **`evaluation/kpi.py`** - Metrics: avg_delay, p95, max, etc.
- **`evaluation/experiments.py`** - Experiment definitions

### Scripts
- **`scripts/run_greedy.py`** - Compare FCFS vs EDD
- **`scripts/run_mip.py`** - Compare with optimization
- **`scripts/run_scenarios_abcd.py`** - Full 4-scenario test

### Tests
- **`tests/test_env_basic.py`** - 15 unit tests

## Using the Package

### Import
```python
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.env.scenario import create_realistic_scenario
from engstellensim.dispatchers.greedy import GreedyDispatcher
```

### Basic Workflow
```python
scenario = create_realistic_scenario(num_trains=15, seed=42)
env = BottleneckEnv(scenario)
dispatcher = GreedyDispatcher(env, strategy="edd")
stats = dispatcher.run_episode()
print(stats)  # {'avg_delay': 3.87, 'p95_delay': 11.00, ...}
```

### Run Experiments
```bash
cd scripts/
python run_scenarios_abcd.py     # Full comparison
python run_greedy.py A            # Scenario A only
pytest ../tests/                  # Run all tests
```

## Architecture

**Clean separation of concerns**:
- **env/** = Simulation (what happens)
- **dispatchers/** = Strategies (how to decide)
- **evaluation/** = Measurement (what worked)
- **scripts/** = Experiments (execute comparisons)
- **tests/** = Validation (ensure correctness)

**No tight coupling** - each strategy can run on any scenario.

## Dependencies

Core (minimal):
- `numpy` - numerics

Optional (per strategy):
- `ortools` - MIP optimization
- `gymnasium` + `stable-baselines3` - RL training

See `../pyproject.toml` for exact versions.

---

**For questions**: See README.md or inline docstrings in specific files.
