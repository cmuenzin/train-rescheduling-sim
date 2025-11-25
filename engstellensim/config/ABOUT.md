# About `configs/`

**Configuration & Static Data**

## TL;DR

YAML scenario definitions (future expansion). Currently mostly empty; scenarios are defined programmatically in `scenario.py`.

## What's Here

```
configs/
├── scenarios/          → YAML scenario definitions (reserved)
└── ABOUT.md            → This file
```

## Current Status

**Most scenarios are generated programmatically** in `engstellensim/env/scenario.py`:
- `create_realistic_scenario()` - Scenario A (baseline)
- `create_scenario_b()` - Scenario B (mixed deadlines)
- `create_scenario_c()` - Scenario C (Poisson arrivals)
- `create_scenario_d()` - Scenario D (complex)

This approach provides:
- ✅ Full programmatic control
- ✅ Reproducible with seeds
- ✅ Dynamic parameter generation
- ✅ Easy to extend

## Future: YAML Configuration

For **very complex scenarios** or **deployment**, we could use YAML:

```yaml
# configs/scenarios/scenario_e.yml
name: "Scenario E: Rush Hour"
description: "High-volume peak traffic with tight deadlines"

bottleneck:
  capacity: 1
  travel_time: 2
  safety_margin: 1

trains:
  - id: 0
    release_time: 0
    scheduled_slot: 5
    urgency: high
  - id: 1
    release_time: 2
    scheduled_slot: 8
    urgency: low
  # ... more trains

parameters:
  num_trains: 30
  total_time: 120
  seed: 42
```

Then load:
```python
scenario = load_scenario("configs/scenarios/scenario_e.yml")
```

## Benefits of YAML (Future)

- Configuration outside code (research reproducibility)
- Easy to version control different scenarios
- Non-programmers can modify parameters
- Clear documentation in scenario files

## Current Approach (Programmatic)

**We currently generate scenarios in code** because:

1. **Parametric**: Functions like `create_scenario_d(num_trains=20, seed=42)`
2. **Flexible**: Mix of uniform, Poisson, bimodal distributions
3. **Reproducible**: RNG seeding ensures determinism
4. **Testable**: Unit tests verify scenario properties

### Example: Scenario B (Mixed Deadlines)

```python
def create_scenario_b(num_trains: int = 15, seed: int = 42) -> Scenario:
    """Scenario B: Mixed deadline urgency (tight/loose)"""
    rng = np.random.RandomState(seed)
    
    trains = []
    for i in range(num_trains):
        release_time = i + rng.randint(1, 4)  # Uniform arrivals
        
        # Bimodal deadlines: 60% tight, 40% loose
        if rng.random() < 0.6:
            deadline_gap = rng.randint(4, 6)   # Tight: 4-6 min
        else:
            deadline_gap = rng.randint(8, 12)  # Loose: 8-12 min
        
        scheduled_slot = release_time + deadline_gap
        trains.append(Train(i, release_time, scheduled_slot))
    
    bottleneck = Bottleneck(capacity=1, travel_time=2)
    return Scenario(trains, bottleneck, time_horizon=150)
```

**Code is the configuration**!

## Design Philosophy

```
Flexibility ← → Reproducibility
     ↑              ↑
Code-based    Seed-controlled
parameters    execution
```

We chose **code-based** because:
- Maintains reproducibility (via seeds)
- Maximum flexibility
- Avoids file I/O overhead
- Easier testing

## If You Need YAML

To add YAML support later:

1. Create `configs/scenarios/*.yml` files
2. Write `engstellensim/config/loader.py`
3. Implement `load_yaml_scenario(path: str) -> Scenario`
4. Update scripts to accept `--config-file` parameter

But for thesis work, **code-based is sufficient and cleaner**.

## Files Map

| Directory | Purpose |
|-----------|---------|
| `scenarios/` | Reserved for future YAML configs (empty now) |
| `../env/scenario.py` | Actual scenario generators (active) |

## Related Files

- `engstellensim/env/scenario.py` - Scenario generators
- `engstellensim/scripts/scenario_utils.py` - Factory wrapper (recommends this)
- `engstellensim/scripts/run_scenarios_abcd.py` - Tests all 4 scenarios

---

**Current Status**: ✅ Programmatic approach sufficient
**Future**: YAML config support if needed for deployment
