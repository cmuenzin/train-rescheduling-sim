# Option 2: Scenario Customization Plan

**Branch**: `feature/option2-customize-scenarios`  
**Goal**: Create new scenarios with interesting variations, regenerate thesis tables, update docs

---

## 📋 Plan: New Scenarios (E-H)

### Scenario E: Peak Hour (High Volume)
**Parameters**:
- 30 trains (2x normal)
- Poisson arrivals (λ=3, denser)
- Bimodal deadlines
- Longer time horizon
- **Use Case**: High-traffic scenarios, capacity testing

**Expected Results**: 
- All strategies struggle (more contention)
- EDD advantage may decrease
- MIP could show more value

### Scenario F: Rush Hour with Priorities
**Parameters**:
- 25 trains with PRIORITY groups
- High-priority trains: tight deadlines
- Low-priority trains: very loose deadlines (background traffic)
- Poisson arrivals
- **Use Case**: Realistic railway operations (express vs freight)

**Expected Results**:
- EDD optimal for high-priority (naturally prioritized)
- Interesting comparison

### Scenario G: Bursty Traffic (Realistic)
**Parameters**:
- 20 trains in 2-3 bursts
- Gaps between bursts
- Mixed deadlines
- **Use Case**: Realistic "wave" patterns in railway

**Expected Results**:
- Bottleneck behavior varies per burst
- Different strategies in different phases

### Scenario H: Variable Bottleneck Speed
**Parameters**:
- 15 trains
- Bottleneck travel_time varies (2-4 min)
- Uniform/Bimodal deadlines
- **Use Case**: Testing robustness to process variation

**Expected Results**:
- EDD still good (deadline-independent)
- MIP must consider speed changes

---

## 🎯 Implementation Strategy

### Step 1: Extend scenario.py
Add 4 new generator functions (E-H) following existing patterns

### Step 2: Update scenario_utils.py
```python
def get_scenario(scenario_name="A", seed=42):
    mapping = {
        "A": create_realistic_scenario,
        "B": create_scenario_b,
        "C": create_scenario_c,
        "D": create_scenario_d,
        "E": create_scenario_e,  # NEW
        "F": create_scenario_f,  # NEW
        "G": create_scenario_g,  # NEW
        "H": create_scenario_h,  # NEW
    }
    # ...
```

### Step 3: Update scripts
- `run_scenarios_abcd.py` → `run_scenarios_abch.py` (or ABCDEFGH)
- `generate_thesis_outputs.py` → support E-H

### Step 4: Regenerate Results
```bash
python engstellensim/scripts/run_scenarios_abch.py
python engstellensim/scripts/generate_thesis_outputs.py
```

### Step 5: Update Docs
- EVALUATION_OUTPUT_PLAN.md: Add scenarios E-H results
- MATHEMATICAL_FOUNDATIONS.md: Add new scenario specs
- Folder ABOUT.md: Reference new scenarios

---

## 🔄 With Option 3 in Mind

These scenarios are designed to be extensible:
- E-H follow same structure as A-D
- Easy to add YAML config later
- Can add constraints (Option 3)
- Can add multi-bottleneck (Option 3)

---

## 📊 Expected New Results

| Scenario | Type | Key Change | Expected EDD Impact |
|----------|------|-----------|-------------------|
| E | Peak Hour | Volume ↑↑ | Advantage ↓ (more chaos) |
| F | Priorities | Structure | Advantage ↑ (EDD picks priority) |
| G | Bursty | Pattern | Depends on burst |
| H | Variable Speed | Robustness | Advantage stable |

---

## ✅ Deliverables

- [x] 4 new scenario generators
- [ ] Updated scenario_utils.py
- [ ] Updated scripts (run_scenarios_abch.py)
- [ ] Regenerated thesis tables
- [ ] Updated EVALUATION_OUTPUT_PLAN.md
- [ ] Updated MATHEMATICAL_FOUNDATIONS.md
- [ ] Updated DOCUMENTATION_GUIDE.md
- [ ] All docs on main (merge to main after verification)

---

## ⏱️ Estimated Time

- Scenario implementation: 30 min
- Script updates: 15 min
- Results generation: 10 min
- Documentation updates: 20 min
- Testing & verification: 15 min
- **Total: ~90 minutes**

---

**Next**: Start implementing scenarios E-H in `env/scenario.py`
