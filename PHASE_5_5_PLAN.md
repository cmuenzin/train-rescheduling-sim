# Phase 5.5: Baseline Scripts Update (Final Polish)

**Goal**: Make all scripts work with Scenarios A-D  
**Status**: IN PROGRESS

## What's Needed

### 1. Update `run_greedy.py` 
- Add scenario selector parameter
- Default: Scenario A
- Usage: `python run_greedy.py B` → runs Scenario B

### 2. Update `run_mip.py`
- Add scenario selector parameter
- Default: Scenario A

### 3. Update `evaluate_all.py`
- Compare all 4 strategies (FCFS, EDD, MIP, RL?) on selected scenario
- Default: Scenario A

### 4. New utility: `scenario_utils.py`
- Central function to get scenario by name
- DRY principle

## Timeline

- Utility: ~5 min
- run_greedy.py: ~10 min
- run_mip.py: ~10 min
- evaluate_all.py: ~10 min
- Testing: ~5 min

**Total: ~40 minutes**

## Then: Phase 6 (Final Documentation)

After 5.5, only Phase 6 remains:
- Update README.md
- Create RESULTS.md with final numbers
- Generate thesis figures
- Final commits & pushes

---

Ready to proceed with 5.5?
