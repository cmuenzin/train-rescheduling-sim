# 📚 Project Documentation Guide

**Navigate the Thesis-Ready Codebase**

---

## Quick Start

### I Just Want Results 📊
```bash
python engstellensim/scripts/run_scenarios_abcd.py
```
Outputs all comparison tables ready for thesis.

### I Want to Understand the Code 🏗️
1. Start here: `engstellensim/ABOUT.md` (package overview)
2. Then read: `engstellensim/env/ABOUT.md` (simulator)
3. Then read: `engstellensim/dispatchers/ABOUT.md` (strategies)

### I Want Thesis-Ready Results 📝
1. Read: `MATHEMATICAL_FOUNDATIONS.md` (formal definitions)
2. Read: `EVALUATION_OUTPUT_PLAN.md` (copy-paste tables)
3. Run: `python engstellensim/scripts/generate_thesis_outputs.py`

---

## Documentation Structure

### Root Level (You Are Here)

| File | Purpose |
|------|---------|
| `README.md` | Main entry point, quick start, usage examples |
| `MATHEMATICAL_FOUNDATIONS.md` | **Formal definitions** - directly copy into thesis |
| `EVALUATION_OUTPUT_PLAN.md` | **Thesis-ready outputs** - tables, charts, examples |
| `RESULTS.md` | Experimental results summary |
| `pyproject.toml` | Python package configuration |

### engstellensim/ (Core Package)

| File | Purpose |
|------|---------|
| `ABOUT.md` | Package overview with ELI5 explanation |
| `env/ABOUT.md` | Simulator engine explanation |
| `dispatchers/ABOUT.md` | Strategy comparison & formulas |
| `evaluation/ABOUT.md` | KPI metrics definitions |
| `scripts/ABOUT.md` | Executable experiments guide |
| `tests/ABOUT.md` | Testing strategy & validation |
| `configs/ABOUT.md` | Configuration approach |

---

## Document Purposes

### 1. MATHEMATICAL_FOUNDATIONS.md 📐

**Use this for**: Formal thesis sections

**Contains**:
- Problem formulation (LP/MIP constraints)
- Strategy definitions with algorithms
- KPI formulas with notation
- Scenario specifications with parameters
- Complexity analysis
- Summary table (ready to copy)

**Best for**: Methods section of thesis

**Example copy**:
> "We formulate the bottleneck dispatch problem as: minimize Σ(actual_exit_time - deadline) subject to capacity constraints..."

---

### 2. EVALUATION_OUTPUT_PLAN.md 📊

**Use this for**: Results section of thesis

**Contains**:
- 4 thesis-ready summary tables (1.1-1.4)
- Per-scenario detailed results (3.A-D)
- RL training logs
- Chart templates
- LaTeX export options
- Integration checklist

**Best for**: Results & discussion sections

**Example copy**:
> "Table 1.2 shows that EDD improves by 35.6% in Scenario B..."

---

### 3. README.md 🚀

**Use this for**: Introduction to code

**Contains**:
- Project overview (what & why)
- Quick start (how to run)
- 5-minute demo
- Core concepts explained
- File structure with descriptions
- Design principles

**Best for**: Appendix or supplementary material

---

### 4. RESULTS.md 📈

**Use this for**: Summary of findings

**Contains**:
- Executive summary
- Experimental setup
- Results by scenario
- Key findings (6 insights)
- Technical contributions
- Conclusions

**Best for**: Quick reference, verifying results

---

### 5. Folder ABOUT.md Files 📁

**Use these for**: Understanding specific components

| Folder | ABOUT.md Contains |
|--------|----------|
| `engstellensim/` | Package structure & purpose |
| `env/` | Simulator classes (Train/Bottleneck/Env) |
| `dispatchers/` | 4 strategies with pros/cons |
| `evaluation/` | KPI calculations & metrics |
| `scripts/` | How to run each experiment |
| `tests/` | 15 unit tests & validation |
| `configs/` | Configuration approach |

**Best for**: Learning specific components

**Example**: Want to understand MIP?
→ Read `engstellensim/dispatchers/ABOUT.md`

---

## How to Use for Thesis

### Step 1: Methods Section
1. Open `MATHEMATICAL_FOUNDATIONS.md`
2. Copy Section 1 (Problem Formulation)
3. Copy Section 2 (Strategy Definitions)
4. Copy Section 4 (KPI Definitions)
5. Adapt to your thesis format

### Step 2: Results Section
1. Run: `python engstellensim/scripts/run_scenarios_abcd.py`
2. Open `EVALUATION_OUTPUT_PLAN.md` Part 2 (Per-Scenario Details)
3. Copy relevant tables and explanations
4. Use Part 4 (Charts) for visualizations

### Step 3: Reproducibility
1. Add README.md link to your appendix
2. Reference GitHub tag: `v1.0-thesis-ready`
3. Include MATHEMATICAL_FOUNDATIONS.md as appendix

### Step 4: Code Listing (if needed)
1. Reference specific files:
   - `engstellensim/env/core_env.py` (BottleneckEnv)
   - `engstellensim/dispatchers/greedy.py` (FCFS/EDD)
   - `engstellensim/dispatchers/mip_dispatcher.py` (MIP)

---

## Workflow Examples

### Scenario 1: "I need Table 1.1 for my thesis"

1. Open `EVALUATION_OUTPUT_PLAN.md`
2. Go to "Part 1: KPI Comparison Tables"
3. Look at "Table 1.1: All Strategies, All Scenarios"
4. Copy it to your thesis
5. Done! ✅

### Scenario 2: "I need to explain my MIP formulation"

1. Open `MATHEMATICAL_FOUNDATIONS.md`
2. Go to "Section 2.3: MIP (Mixed Integer Programming)"
3. Copy the formulation with variables & constraints
4. Paste into Methods section
5. Done! ✅

### Scenario 3: "I need to reproduce all results"

1. Open terminal in project root
2. Run: `python engstellensim/scripts/run_scenarios_abcd.py`
3. All results regenerated deterministically (same seed)
4. Done! ✅

### Scenario 4: "I need new results with different parameters"

1. Edit: `engstellensim/env/scenario.py`
2. Modify generator function (e.g., `create_scenario_b()`)
3. Run: `python engstellensim/scripts/run_scenarios_abcd.py`
4. New results automatically generated
5. Done! ✅

---

## Key Insights (Copy-Paste Ready)

### For Findings Section

**Finding 1: EDD Effectiveness**
```
EDD is most effective when deadline distribution is bimodal
(tight vs loose). In Scenario B, EDD achieves 35.6% improvement
over FCFS—the peak performance across all tested scenarios.
```

**Finding 2: MIP Behavior**
```
Our OR-Tools CP-SAT optimizer converges to EDD across all scenarios.
This indicates EDD is near-optimal for these problem instances and
suggests more complex constraints would be needed for MIP advantage.
```

**Finding 3: Deadline vs Arrival**
```
Deadline structure (urgency differentiation) is the primary driver
of strategy performance. Arrival pattern variability (Poisson) has
minimal impact on heuristic effectiveness compared to deadline type.
```

---

## Common Questions

### Q: How do I cite this work?

**A**: Use the GitHub link with tag:
```
https://github.com/cmuenzin/dispatchEnv (tag: v1.0-thesis-ready)
```

### Q: Can I modify scenarios?

**A**: Yes! Edit `engstellensim/env/scenario.py`, then run:
```bash
python engstellensim/scripts/run_scenarios_abcd.py
```

### Q: How do I regenerate specific results?

**A**: Each script is parameterizable:
```bash
python engstellensim/scripts/run_greedy.py A   # Scenario A
python engstellensim/scripts/run_mip.py B      # Scenario B with MIP
```

### Q: Where are the formulas?

**A**: In `MATHEMATICAL_FOUNDATIONS.md` with LaTeX notation.

### Q: How do I export results to LaTeX?

**A**: See `EVALUATION_OUTPUT_PLAN.md` Part 6 (Quick Commands).

---

## File Map (All Documentation)

```
ROOT
├── README.md                        ← Start here (overview)
├── MATHEMATICAL_FOUNDATIONS.md      ← Copy to thesis (methods)
├── EVALUATION_OUTPUT_PLAN.md        ← Copy to thesis (results)
├── RESULTS.md                       ← Quick reference
├── PROJECT_STATUS.md                ← Not found (cleaned up)
│
└── engstellensim/
    ├── ABOUT.md                     ← Package overview
    ├── env/ABOUT.md                 ← Simulator explanation
    ├── dispatchers/ABOUT.md         ← Strategy comparison
    ├── evaluation/ABOUT.md          ← KPI definitions
    ├── scripts/ABOUT.md             ← How to run experiments
    ├── tests/ABOUT.md               ← Test descriptions
    └── configs/ABOUT.md             ← Configuration approach
```

---

## Quick Navigation

| I Want To... | Read This | Location |
|---|---|---|
| Understand the whole project | `README.md` | Root |
| Learn about simulator | `env/ABOUT.md` | `engstellensim/` |
| Understand strategies | `dispatchers/ABOUT.md` | `engstellensim/` |
| See formal definitions | `MATHEMATICAL_FOUNDATIONS.md` | Root |
| Get thesis tables | `EVALUATION_OUTPUT_PLAN.md` | Root |
| Run experiments | `scripts/ABOUT.md` | `engstellensim/` |
| Understand tests | `tests/ABOUT.md` | `engstellensim/` |

---

## Tips for Thesis Integration

✅ **DO**:
- Copy tables from `EVALUATION_OUTPUT_PLAN.md` directly
- Reference formulas from `MATHEMATICAL_FOUNDATIONS.md`
- Include GitHub link with tag for reproducibility
- Run scripts to verify results before submission

❌ **DON'T**:
- Modify code without running tests (`pytest`)
- Copy results without understanding them
- Cite specific results without seed reference

---

## Support

**All documentation is self-contained.** If something is unclear:

1. Check the relevant ABOUT.md (ELI5 explanation)
2. Look at inline code docstrings
3. Run the example scripts
4. Review MATHEMATICAL_FOUNDATIONS.md for formal definitions

---

**Project Status**: ✅ Thesis-Ready (v1.0)  
**Documentation Quality**: ELI5 + Formal + Copy-Paste Ready  
**Last Updated**: November 8, 2025

---

**START HERE**: Pick your use case above and follow the linked file! 🎯
