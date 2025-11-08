# Option 3: YAML Config & Extended Features - Detailed Plan

**Date**: November 8, 2025  
**Branch**: `feature/option3-yaml-config`  
**Goal**: Make scenario creation config-driven, add new scenarios (I-L), extend dispatcher capabilities

---

## Overview: Why Option 3?

**Current State (After Option 2)**:
- ✅ 8 scenarios (A-H) hardcoded as Python functions
- ✅ Working baseline, but not flexible
- ✅ Adding new scenarios requires code changes + testing

**Option 3 Goal**:
- Make scenarios **declarative** (YAML config)
- Add **new scenarios I-L** (4 more for comprehensive coverage)
- Add **new dispatchers** (constraint-based, adaptive)
- Keep code **lean and maintainable**

---

## Part 1: YAML Configuration System

### 1.1 Design: Scenario YAML Format

**Philosophy**: All scenario parameters in YAML, zero Python code for scenario definition.

```yaml
# scenarios/scenario_a.yml - Baseline
scenario:
  name: "A"
  description: "Baseline (Uniform Arrivals / Uniform Deadlines)"
  num_trains: 15
  
arrivals:
  type: "uniform"
  parameters:
    min_gap: 1      # min minutes between trains
    max_gap: 3      # max minutes between trains
    seed: 42
  
deadlines:
  type: "uniform"  # single deadline offset
  parameters:
    offset: 5       # all deadlines = release + 5 min
    
bottleneck:
  capacity: 1
  travel_time: 2
  safety_margin: 1
  
time_horizon_buffer: 50  # add to max deadline for horizon
```

**More examples**:

```yaml
# scenarios/scenario_e_peak_hour.yml
scenario:
  name: "E"
  description: "Peak Hour (30 trains, dense Poisson)"
  num_trains: 30
  
arrivals:
  type: "poisson"
  parameters:
    lambda: 3.0    # dense traffic
    seed: 42

deadlines:
  type: "bimodal"
  parameters:
    high_prob: 0.5
    high_offset: 1      # tight
    low_offset: 15      # loose
    base_offset: 2      # bottleneck travel time

bottleneck:
  capacity: 1
  travel_time: 2
  safety_margin: 1

time_horizon_buffer: 100
```

```yaml
# scenarios/scenario_f_priorities.yml
scenario:
  name: "F"
  description: "Priorities (60% high, 40% low)"
  num_trains: 25

arrivals:
  type: "poisson"
  parameters:
    lambda: 2.0
    seed: 42

deadlines:
  type: "priority_groups"
  parameters:
    high_priority_ratio: 0.6
    high_deadline: 2        # express trains: tight
    low_deadline: 30        # freight trains: loose
    base_offset: 2

bottleneck:
  capacity: 1
  travel_time: 2
  safety_margin: 1

time_horizon_buffer: 80
```

### 1.2 YAML Parser Implementation

**New file**: `engstellensim/config/scenario_loader.py`

```python
"""Load scenarios from YAML config files."""

import yaml
from pathlib import Path
from typing import Dict, Any
from engstellensim.env.scenario import Scenario, Train, Bottleneck, Link
import random
import math


class YAMLScenarioLoader:
    """Load scenario definitions from YAML files."""
    
    def __init__(self, config_dir: str = "engstellensim/configs/scenarios"):
        self.config_dir = Path(config_dir)
    
    def load_scenario(self, scenario_name: str, seed: int = 42) -> Scenario:
        """Load scenario from YAML file."""
        yaml_file = self.config_dir / f"scenario_{scenario_name.lower()}.yml"
        
        if not yaml_file.exists():
            raise FileNotFoundError(f"Scenario config not found: {yaml_file}")
        
        with open(yaml_file) as f:
            config = yaml.safe_load(f)
        
        # Parse config and generate scenario
        return self._build_scenario(config, seed)
    
    def _build_scenario(self, config: Dict, seed: int) -> Scenario:
        """Build Scenario object from YAML config."""
        scenario_cfg = config["scenario"]
        arrivals_cfg = config["arrivals"]
        deadlines_cfg = config["deadlines"]
        bottleneck_cfg = config["bottleneck"]
        
        # Generate trains
        trains = self._generate_trains(
            scenario_cfg["num_trains"],
            arrivals_cfg,
            deadlines_cfg,
            seed
        )
        
        # Create bottleneck(s)
        bottlenecks = [Bottleneck(
            id=0,
            capacity=bottleneck_cfg["capacity"],
            travel_time=bottleneck_cfg["travel_time"],
            safety_margin=bottleneck_cfg["safety_margin"],
        )]
        
        # Create links
        links = []  # For now, single bottleneck
        
        # Calculate time horizon
        max_scheduled = max(t.scheduled_slot for t in trains)
        time_horizon = max_scheduled + config.get("time_horizon_buffer", 50)
        
        return Scenario(
            trains=trains,
            bottlenecks=bottlenecks,
            links=links,
            time_horizon=time_horizon,
            dt=1,
        )
    
    def _generate_trains(self, num_trains: int, arrivals_cfg: Dict, 
                        deadlines_cfg: Dict, seed: int) -> list:
        """Generate trains based on YAML config."""
        random.seed(seed)
        trains = []
        
        # Generate arrivals
        release_times = self._generate_arrivals(num_trains, arrivals_cfg)
        
        # Generate deadlines
        deadlines = self._generate_deadlines(num_trains, release_times, deadlines_cfg)
        
        # Create train objects
        for i in range(num_trains):
            trains.append(Train(
                id=i,
                release_time=release_times[i],
                scheduled_slot=deadlines[i],
            ))
        
        return trains
    
    def _generate_arrivals(self, num_trains: int, cfg: Dict) -> list:
        """Generate arrival times based on config."""
        arrival_type = cfg["type"]
        params = cfg["parameters"]
        
        if arrival_type == "uniform":
            times = []
            current_time = 0
            for i in range(num_trains):
                gap = random.randint(params["min_gap"], params["max_gap"])
                current_time += gap
                times.append(current_time)
            return times
        
        elif arrival_type == "poisson":
            lambda_rate = params["lambda"]
            times = []
            current_time = 0
            for i in range(num_trains):
                inter_arrival = -math.log(random.random()) / lambda_rate
                current_time += int(inter_arrival) + 1
                times.append(current_time)
            return times
        
        else:
            raise ValueError(f"Unknown arrival type: {arrival_type}")
    
    def _generate_deadlines(self, num_trains: int, release_times: list, 
                           cfg: Dict) -> list:
        """Generate deadlines based on config."""
        deadline_type = cfg["type"]
        params = cfg["parameters"]
        
        if deadline_type == "uniform":
            offset = params["offset"]
            return [rt + offset for rt in release_times]
        
        elif deadline_type == "bimodal":
            high_prob = params["high_prob"]
            high_offset = params["high_offset"]
            low_offset = params["low_offset"]
            base = params.get("base_offset", 0)
            
            deadlines = []
            for i, rt in enumerate(release_times):
                if random.random() < high_prob:
                    deadlines.append(rt + high_offset)
                else:
                    deadlines.append(rt + low_offset + base)
            return deadlines
        
        elif deadline_type == "priority_groups":
            high_ratio = params["high_priority_ratio"]
            high_dl = params["high_deadline"]
            low_dl = params["low_deadline"]
            base = params.get("base_offset", 0)
            
            deadlines = []
            for i, rt in enumerate(release_times):
                if random.random() < high_ratio:
                    deadlines.append(rt + high_dl)
                else:
                    deadlines.append(rt + low_dl + base)
            return deadlines
        
        else:
            raise ValueError(f"Unknown deadline type: {deadline_type}")
```

---

## Part 2: New Scenarios (I-L)

### 2.1 Scenario Definitions

**Scenario I: Multi-Wave (Realistic Railway)**
```
Description: Multiple arrival waves (4 waves), different deadline distributions per wave
Trains: 32
Waves: 4 × 8 trains, 15-min gaps between waves
Deadlines: Waves 1,3 = tight, Waves 2,4 = loose (realistic day pattern)
Purpose: Complex temporal patterns, real-world railway scheduling
```

**Scenario J: Dynamic Bottleneck (Process Variation)**
```
Description: Bottleneck speed degrades over time (simulating wear/congestion)
Trains: 20
Arrivals: Poisson (λ=1.5)
Deadlines: Bimodal
Travel time: Starts 2min, increases to 3.5min over time (t > 30)
Purpose: Adaptive dispatcher requirement, realistic degradation
```

**Scenario K: Constraint-Based (SLA Requirements)**
```
Description: Trains have hard SLA constraints (must pass by time T)
Trains: 22
Arrivals: Poisson (λ=2.0)
Deadlines: Hard constraints (binary: pass before T or fail)
Time window: 40% of trains have 5-min window, 60% have 20-min window
Purpose: Test constraint satisfaction, penalty-based optimization
```

**Scenario L: Hybrid Network (Two Bottlenecks)**
```
Description: Two sequential bottlenecks (Engstelle1 → Engstelle2)
Trains: 25
Arrivals: Poisson (λ=1.8)
Deadlines: Bimodal
Topology: Approach → BN1 (2min) → Station → BN2 (1.5min) → Destination
Purpose: Multi-bottleneck coordination, network scheduling
```

### 2.2 YAML Files to Create

```
engstellensim/configs/scenarios/
├── scenario_a.yml
├── scenario_b.yml
├── ... (A-H already exist in Python, we'll create YAML versions)
├── scenario_i_multi_wave.yml      ← NEW
├── scenario_j_dynamic_bottleneck.yml  ← NEW
├── scenario_k_constraints.yml     ← NEW
└── scenario_l_hybrid_network.yml  ← NEW
```

---

## Part 3: New Dispatchers

### 3.1 Constraint-Based Dispatcher

**File**: `engstellensim/dispatchers/constraint_dispatcher.py`

```python
"""Constraint-based dispatcher using constraint satisfaction."""

class ConstraintDispatcher:
    """
    Dispatcher that respects hard constraints.
    
    Constraints:
    - SLA: Train must pass bottleneck by deadline
    - Sequencing: Train N can't pass before train M
    """
    
    def decide(self, env) -> int:
        """
        Decide which train to dispatch based on constraints.
        
        Priority:
        1. Trains violating SLA (past deadline)
        2. Trains closest to deadline
        3. EDD for ties
        """
        waiting = env.get_waiting_trains()
        if not waiting:
            return -1
        
        # Find trains violating SLA
        at_risk = [t for t in waiting if t.scheduled_slot < env.t]
        
        if at_risk:
            # Dispatch earliest at-risk train (EDD)
            return min(at_risk, key=lambda t: t.scheduled_slot).id
        
        # Otherwise, use EDD
        return min(waiting, key=lambda t: t.scheduled_slot).id
```

### 3.2 Adaptive Dispatcher

**File**: `engstellensim/dispatchers/adaptive_dispatcher.py`

```python
"""Adaptive dispatcher that learns from environment feedback."""

class AdaptiveDispatcher:
    """
    Dispatcher that adapts strategy based on:
    - Current queue length
    - Average delay
    - Time remaining vs trains remaining
    """
    
    def __init__(self, env):
        self.env = env
        self.strategy_history = []
    
    def decide(self, env) -> int:
        """Adapt strategy based on environment state."""
        waiting = env.get_waiting_trains()
        if not waiting:
            return -1
        
        queue_length = len(waiting)
        time_remaining = env.time_horizon - env.t
        trains_remaining = len([t for t in env.scenario.trains if t.status != "done"])
        
        # If queue growing, use FCFS (reduce backlog)
        if queue_length > 5:
            return min(waiting, key=lambda t: t.release_time).id
        
        # If queue manageable, use EDD (minimize delays)
        else:
            return min(waiting, key=lambda t: t.scheduled_slot).id
```

---

## Part 4: Documentation Updates

### 4.1 New Documentation Files

**File**: `OPTION3_CONFIG_GUIDE.md`
- How to create scenarios via YAML
- YAML schema reference
- Examples for each scenario type
- Extension guide (add new arrival/deadline types)

**File**: `OPTION3_ARCHITECTURE.md`
- Architecture changes (config-driven vs code-driven)
- Module dependencies
- Extension points for new dispatchers
- Performance implications

### 4.2 Updated Documentation

**MATHEMATICAL_FOUNDATIONS.md**:
- Add sections 4I-4L with formal specs
- Add comparison table (A-L, 12 scenarios)

**EVALUATION_OUTPUT_PLAN.md**:
- Add Table 2.1: Scenarios I-L results
- Add Table 2.2: Comparison A-L
- Thesis-ready outputs for extended set

---

## Part 5: Implementation Roadmap

### Phase 5a: YAML Infrastructure (Day 1)
- [ ] Create `engstellensim/config/` directory
- [ ] Implement `scenario_loader.py` (YAMLScenarioLoader class)
- [ ] Create YAML files for scenarios A-H (convert Python → YAML)
- [ ] Test: Load all A-H from YAML, verify identical results
- [ ] Update `scenario_utils.py` to use YAML loader

**Estimated time**: 30-45 min

### Phase 5b: New Scenarios I-L (Day 1)
- [ ] Design YAML configs for scenarios I-L
- [ ] Create YAML files: scenario_i.yml through scenario_l.yml
- [ ] Test: Load all I-L, verify train counts
- [ ] Verify scenario properties (arrivals, deadlines, topology)

**Estimated time**: 30-45 min

### Phase 5c: New Dispatchers (Day 2)
- [ ] Implement `constraint_dispatcher.py`
- [ ] Implement `adaptive_dispatcher.py`
- [ ] Add dispatch method variants to `env_wrapper.py`
- [ ] Test both dispatchers on scenario C (simple test)

**Estimated time**: 30-45 min

### Phase 5d: Evaluation & Documentation (Day 2)
- [ ] Run evaluation on scenarios A-L (all 12)
- [ ] Compare all dispatchers (FCFS, EDD, MIP, Constraint, Adaptive)
- [ ] Generate thesis-ready tables (Table 2.1, 2.2)
- [ ] Update MATHEMATICAL_FOUNDATIONS.md
- [ ] Update EVALUATION_OUTPUT_PLAN.md
- [ ] Create OPTION3_CONFIG_GUIDE.md
- [ ] Create OPTION3_ARCHITECTURE.md

**Estimated time**: 1-1.5 hours

### Phase 5e: Testing & Merge (Day 2)
- [ ] All 15 unit tests pass
- [ ] All 12 scenarios load + execute
- [ ] All 5 dispatchers work on all 12 scenarios
- [ ] Git commit + push feature branch
- [ ] Merge to main
- [ ] Create OPTION3_STATUS_UPDATE.md

**Estimated time**: 30 min

---

## Part 6: Expected Outcomes

### Code Changes
- **+200 lines**: `scenario_loader.py` (YAML parser)
- **+150 lines**: Dispatcher implementations (constraint, adaptive)
- **+0 lines**: `scenario.py` (no changes needed!)
- **~600 lines**: YAML config files
- **Total**: ~950 lines

### Documentation
- `OPTION3_CONFIG_GUIDE.md`: 400 lines
- `OPTION3_ARCHITECTURE.md`: 300 lines
- Updated `MATHEMATICAL_FOUNDATIONS.md`: +150 lines
- Updated `EVALUATION_OUTPUT_PLAN.md`: +200 lines
- Updated `README.md`: +50 lines
- **Total**: ~1100 lines

### Test Results Expected
```
Scenarios A-L: 12 scenarios working
Dispatchers: FCFS, EDD, MIP, Constraint, Adaptive (5 total)
Combinations: 12 × 5 = 60 evaluations
Expected: All passing, no errors
```

### Performance Summary Expected
```
Scenario I (Multi-Wave):    Mixed results (4 waves, different complexity)
Scenario J (Dynamic Speed): Strategy adaptation needed
Scenario K (Constraints):   Constraint satisfaction rate ~95%+
Scenario L (Hybrid):        Coordination between 2 bottlenecks
```

---

## Part 7: Git Strategy

**Branch**: `feature/option3-yaml-config`

**Commits**:
1. "Option 3 Phase 5a: YAML infrastructure & scenario loader"
2. "Option 3 Phase 5b: New scenarios I-L config"
3. "Option 3 Phase 5c: New dispatchers (constraint, adaptive)"
4. "Option 3 Phase 5d: Evaluation & documentation updates"
5. "Option 3 Phase 5e: Final testing & status"

**Merge to main**: After all tests pass and docs complete

---

## Part 8: Success Criteria

✅ **Implementation Success**:
- [ ] YAMLScenarioLoader works for all A-L
- [ ] All scenarios load consistently from YAML
- [ ] New dispatchers work without errors
- [ ] All 15 unit tests pass

✅ **Evaluation Success**:
- [ ] All 12 scenarios execute successfully
- [ ] All 5 dispatchers tested on all scenarios
- [ ] Performance results reasonable
- [ ] Results reproducible (deterministic)

✅ **Documentation Success**:
- [ ] YAML schema documented
- [ ] New scenarios described formally
- [ ] New dispatchers explained
- [ ] Tables 2.1, 2.2 ready for thesis

✅ **Git/Merge Success**:
- [ ] Feature branch clean, ready for merge
- [ ] No conflicts with main
- [ ] All commits squashed or well-organized
- [ ] Merged successfully to main

---

## Part 9: Next After Option 3

### If Option 3 Successful:
✅ **Project is thesis-ready**:
- 12 comprehensive scenarios (A-L)
- 5 dispatcher strategies
- YAML-driven, extensible architecture
- Full documentation
- Ready for thesis Methods/Results sections

### Potential Option 4 (Future):
- Multi-bottleneck network optimization
- Stochastic demand modeling
- Real railway data integration
- RL policy convergence analysis

---

## Timeline Estimate

| Phase | Time | Cumulative |
|-------|------|-----------|
| 5a: YAML Infra | 30-45 min | 30-45 min |
| 5b: Scenarios I-L | 30-45 min | 60-90 min |
| 5c: Dispatchers | 30-45 min | 90-135 min |
| 5d: Eval & Docs | 60-90 min | 150-225 min |
| 5e: Testing & Merge | 30 min | 180-255 min |
| **TOTAL** | | **3-4.5 hours** |

---

## Status: Ready to Start ✅

All infrastructure in place. Option 3 ready to implement.

**Next command**: Start with Phase 5a (YAML infrastructure)

