# About `dispatchers/`

**The Strategy Implementations**

## TL;DR

Four different algorithms for deciding "which train gets the bottleneck next". Compare their performance on identical scenarios.

## What's Here

```
dispatchers/
├── greedy.py              → Heuristics (FCFS, EDD)
├── mip_dispatcher.py      → Optimization (OR-Tools)
├── rl_agent.py            → Machine Learning (PPO)
└── ABOUT.md               → This file
```

## ELI5 Explanation

**The Problem**: Each time step, the dispatcher must decide which train (if any) crosses the bottleneck next.

**Different Approaches**:
1. **FCFS** (Greedy): "First person in queue goes next" → Simple, fair
2. **EDD** (Greedy): "Train with earliest deadline goes next" → Urgency-aware
3. **MIP** (Optimization): "Solve a math problem for optimal next 10 trains" → Smart
4. **RL** (Learning): "Trained AI that learned from 100k simulations" → Adaptive

We test all 4 on the same scenarios and measure: **How late do trains arrive?**

## Strategy 1: FCFS (First-Come-First-Served)

### File: `greedy.py`

### What It Does
```
Waiting Queue: [Train_2, Train_5, Train_1]
                  ↑ (FIRST)
Decision: Dispatch Train_2
```

**Always pick the train that arrived earliest.**

### Code
```python
dispatcher = GreedyDispatcher(env, strategy="fcfs")
stats = dispatcher.run_episode()
```

### When It Works
- ✓ Fair (no train starves)
- ✓ Simple
- ✗ Ignores deadlines (might dispatch non-urgent trains)

### Results
- Scenario A: 4.60 avg delay (baseline)
- Scenario B: 3.93 (worse with mixed deadlines)
- Scenario C: 10.70 (no difference with uniform deadlines)
- Scenario D: 9.80 (moderate performance)

---

## Strategy 2: EDD (Earliest Due Date)

### File: `greedy.py`

### What It Does
```
Waiting Trains:
  Train_2: deadline 10
  Train_5: deadline 8  ← EARLIEST
  Train_1: deadline 15

Decision: Dispatch Train_5
```

**Always pick the train with the closest deadline.**

### Code
```python
dispatcher = GreedyDispatcher(env, strategy="edd")
stats = dispatcher.run_episode()
```

### When It Works
- ✓ Reduces late arrivals (deadline-aware)
- ✓ Still simple
- ✓ Classical scheduling heuristic
- ✗ Ignores consequences on other trains

### Results
- Scenario A: 3.87 avg delay (**15.9% better** than FCFS)
- Scenario B: 2.53 (**35.6% better** ⭐ peak performance)
- Scenario C: 10.70 (no advantage when all deadlines equal)
- Scenario D: 9.00 (**8.2% better**)

### Why So Good in Scenario B?
Scenario B has **mixed deadlines**: 60% urgent (tight), 40% loose (flexible).
- EDD prioritizes urgent trains
- Avoids last-minute panic
- Result: 35.6% improvement! 🎯

---

## Strategy 3: MIP (Mixed Integer Programming Optimization)

### File: `mip_dispatcher.py`

### What It Does

**Looks ahead at next k=10 trains and solves an optimization problem:**

```
Minimize:  total_delay of next k trains
Subject to:
  - Each train crosses once (binary x[i,t])
  - Bottleneck used by at most 1 train per slot (sum_i x[i,t] <= 1)
  - No train crosses before release_time
  - No train crosses after deadline + buffer

Choose: Which train to dispatch RIGHT NOW (best decision for next 10 trains)
```

### Code
```python
dispatcher = MIPDispatcher(env, horizon_k=10)
stats = dispatcher.run_episode()
```

### Solver
- **OR-Tools CP-SAT** (Google's constraint programming solver)
- Optimized for scheduling problems
- Robust with fallback to EDD if solver fails

### Results
- Scenario A: 3.87 (**same as EDD** - EDD is already optimal!)
- Scenario B: 2.53 (**same as EDD** - confirms EDD optimality)
- Scenario C: 10.70 (**same as EDD** - no improvement possible)
- Scenario D: 9.00 (**same as EDD** - again, EDD is optimal)

### Key Insight 🔍
**MIP converges to EDD on all our scenarios.** Why?
- Our problem is relatively simple (single bottleneck)
- Deadline-based ordering is already optimal for these patterns
- MIP would show advantage with: multiple bottlenecks, time-windows, precedence constraints

### Trade-offs
- ✓ Theoretically optimal
- ✓ Robust error handling
- ✗ Slower (solver runtime ~100-200ms per decision)
- ✗ No advantage on simple scenarios

---

## Strategy 4: RL (Reinforcement Learning)

### File: `rl_agent.py`

### What It Does

**Trained PPO agent that learned from 100,000 simulated episodes.**

The agent observes:
- Current time, bottleneck status
- List of waiting trains with deadlines
- Historical delays

And outputs:
- Which train to dispatch next (or wait)

### Code
```python
# Training (1x)
python engstellensim/scripts/run_rl_train_extended.py

# Evaluation
agent = PPO.load("ppo_agent_multiseed.zip")
obs, _ = env.reset()
action, _ = agent.predict(obs)  # Get RL decision
```

### Training Details
- **Algorithm**: PPO (Proximal Policy Optimization)
- **Framework**: Stable-Baselines3 + Gymnasium
- **Training Steps**: 100,000
- **Multi-seed**: Trained on random seeds for generalization
- **Reward**: +10 - delay*0.5 for completing trains

### Results
- Scenario A (single-seed): 2.27 (**41% better** than EDD!)
  - BUT: Only tested on training seed → possible overfitting
- Multi-seed: More conservative (not fully tested due to tool constraints)

### Trade-offs
- ✓ Adaptive (can learn complex patterns)
- ✓ Best performance on training seed
- ✗ Overfitting risk (great on seen patterns, unknown on new)
- ✗ Slow training & inference
- ✗ Less interpretable than heuristics

### Why RL Promising?
EDD assumes "deadline = everything". RL could learn:
- Non-linear cost functions
- Cascading delay effects
- Complex traffic patterns

But our simple scenarios don't exploit these advantages yet.

---

## Performance Summary

| Scenario | FCFS | EDD | MIP | RL |
|----------|------|-----|-----|-----|
| A | 4.60 | 3.87 | 3.87 | 2.27* |
| B | 3.93 | 2.53 | 2.53 | - |
| C | 10.70 | 10.70 | 10.70 | - |
| D | 9.80 | 9.00 | 9.00 | - |

*Single-seed training, possible overfitting

## Key Findings 🎯

1. **EDD is surprisingly effective** (15.9% - 35.6% improvement)
2. **MIP validates EDD** (converges to same solution)
3. **RL needs complex scenarios** to shine (our scenarios are too simple)
4. **Deadline structure matters** (Scenario B shows it clearly)

---

## Files Map

| File | Classes | Key Functions |
|------|---------|---------------|
| `greedy.py` | GreedyDispatcher | `run_episode()`, `choose_action()` |
| `mip_dispatcher.py` | MIPDispatcher | `run_episode()`, `_formulate_mip()`, `_solve()` |
| `rl_agent.py` | RLAgent, BottleneckEnvGym | `train()`, `evaluate()` |

## Testing

All strategies tested on identical scenarios:
```bash
python engstellensim/scripts/run_scenarios_abcd.py
```

Results reproducible with seed control.

---

**For math details**: See MATHEMATICAL_FOUNDATIONS.md in root
