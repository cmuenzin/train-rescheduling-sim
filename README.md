# DispatchEnv – Railway Bottleneck Dispatching Simulation

> **Bachelor Thesis Submission Version**  
> Vergleich von Dispatching-Strategien für Engstellen im Schienenverkehr

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Python**: ≥3.10 | **Version**: 2.1.7

## Überblick

Modelliert ein realistisches Engstellen-Szenario mit:
- **Engstelle** (Bottleneck) mit Kapazität 1 und konfigurierbarer Durchlaufzeit
- **Mehreren Zügen** mit Release-Zeit (Ankunft) und Sollzeit (Deadline)
- **Diskreter Zeitsimulation** (Zeitschritte)
- **Zentraler Leitstelle** die in jedem Schritt entscheidet, welcher Zug die Engstelle passiert

## Forschungsbeitrag

Vergleich von **4 Dispatching-Strategien** über **12 Szenarien (A–L)** mit realistischen Variationen:

| Strategy | Type | Implementation |
|----------|------|-----------------|
| **FCFS** | Heuristic | First-Come-First-Served |
| **EDD** | Heuristic | Earliest Due Date |
| **MIP** | Optimization | OR-Tools CP-SAT Lookahead (k=10) |
| **RL** | Learning | PPO (Gymnasium wrapper, 100k steps) |

Szenarien: 12 (A–L) – heterogene Ankünfte/Deadlines und Dichten. Beispiele und Factory in `engstellensim/scripts/scenario_utils.py`.

## Schnellstart

### Installation

```bash
# Repository klonen
cd /path/to/dispatchEnv

# Virtual Environment (empfohlen)
python -m venv venv
source venv/bin/activate  # Linux/macOS
# oder: venv\Scripts\activate  # Windows

# Dependencies installieren
pip install -r requirements.txt
```

### Kurze Demo

```bash
# Greedy Heuristiken (FCFS vs EDD) auf Szenario A
python engstellensim/scripts/run_greedy.py A

# MIP vs Greedy auf Szenario B
python engstellensim/scripts/run_mip.py B

# Vollständiger Benchmark (alle 12 YAML-Szenarien A–L)
python engstellensim/scripts/evaluate_all_benchmarks.py

# Einfache Hold-Out Robustheit (Greedy Seeds)
python engstellensim/scripts/evaluate_holdout_simple.py

# RL Training (optional; benötigt gymnasium + stable-baselines3)
python engstellensim/scripts/run_rl_train.py

# Tests
pytest -q
```

## Projektstruktur

```
engstellensim/
├── env/
│   ├── core_env.py              # BottleneckEnv (Kern-Simulator)
│   ├── scenario.py              # Scenario + Train + Bottleneck Klassen
│   │   ├── create_realistic_scenario()     # Scenario A (Baseline)
│   │   ├── create_scenario_b()             # Scenario B (Mixed Deadlines)
│   │   ├── create_scenario_c()             # Scenario C (Poisson)
│   │   └── create_scenario_d()             # Scenario D (Complex)
│   ├── env_wrapper.py           # BottleneckEnvGym (Gymnasium interface)
│   └── state_representation.py  # Optional numerische Observationen
├── dispatchers/
│   ├── greedy.py                # FCFS + EDD Heuristiken
│   ├── mip_dispatcher.py        # OR-Tools CP-SAT Optimizer
│   └── rl_agent.py              # PPO Training & Evaluation
├── evaluation/
│   ├── kpi.py                   # KPI-Berechnung
│   └── experiments.py           # Experiment-Definitionen
├── scripts/
│   ├── scenario_utils.py        # Programmatic factory (A–H)
│   ├── run_greedy.py            # FCFS vs EDD KPIs
│   ├── run_mip.py               # FCFS vs EDD vs MIP
│   ├── run_full_evaluation.py   # Dispatcher sweep (ausgewählter Satz)
│   ├── evaluate_all_benchmarks.py # Unified benchmark (A–L via YAML)
│   ├── run_rl_train.py          # PPO Training Beispiel
│   └── evaluate_holdout_simple.py # Seed Robustheit (Greedy)
├── models/
│   ├── ppo_agent_extended.zip   # Single-seed trained model
│   └── ppo_agent_multiseed.zip  # Multi-seed trained model
└── tests/
    ├── test_env_basic.py        # Kern-Übergänge & KPIs
    ├── test_new_dispatchers.py  # Dispatcher Verhalten
    └── test_yaml_loader.py      # YAML Szenario-Lader

RESULTS.md                  # Complete experimental results
PHASES_5_3_TO_6.md         # Phase documentation
PROJECT_MASTER_PLAN.md     # Overall roadmap
pyproject.toml             # Project configuration
```

## Kern-Konzepte

### BottleneckEnv

```python
from engstellensim.env.scenario import create_realistic_scenario
from engstellensim.env.core_env import BottleneckEnv

scenario = create_realistic_scenario(num_trains=15, seed=42)
env = BottleneckEnv(scenario)

# Episode
obs_dict = env.reset()
while not done:
    train_id = choose_dispatch_decision(obs_dict, waiting_trains)
    obs_dict, reward, done, info = env.step(train_id)

stats = env.get_completion_stats()  # KPIs: avg_delay, p95, max, etc.
```

**State (obs_dict)**:
- `time`: Current time step
- `bottleneck_free`: Is bottleneck available?
- `waiting_trains`: List of waiting train IDs
- `train_info`: Per-train status & metrics

**Action**:
- `int`: Dispatch train with this ID
- `None`: Wait (bottleneck busy)

**Reward** (for RL):
- `+10 - delay*0.5` when train completes
- `-0.01` per step (efficiency penalty)

### Train Lifecycle

```
NOT_ARRIVED → WAITING → IN_BOTTLENECK → DONE
```

- **NOT_ARRIVED**: t < release_time
- **WAITING**: Ready at approach, waiting for dispatcher
- **IN_BOTTLENECK**: Traversing (duration = travel_time)
- **DONE**: Exited, delay = exit_time - scheduled_slot

### KPIs

Per episode:
- **avg_delay**: Mean delay (primary metric)
- **p95_delay**: 95th percentile
- **max_delay**: Maximum delay
- **throughput**: Trains/step
- **completed_trains**: Count of finished trains

## Strategien

### Greedy (FCFS / EDD)

```python
from engstellensim.dispatchers.greedy import GreedyDispatcher
env = BottleneckEnv(scenario)
dispatcher = GreedyDispatcher(env, strategy="edd")  # or "fcfs"
stats = dispatcher.run_episode()
```

- **FCFS**: Dispatch oldest waiting train
- **EDD**: Dispatch train with earliest deadline

### MIP (Receding Horizon)

```python
from engstellensim.dispatchers.mip_dispatcher import MIPDispatcher
env = BottleneckEnv(scenario)
dispatcher = MIPDispatcher(env, horizon_k=10)
stats = dispatcher.run_episode()
```

- Lookahead optimization: Consider next k trains
- Cost model: delay + impact on others
- OR-Tools CP-SAT solver
- Robust fallback to EDD if solver fails

### RL (PPO with Gymnasium)

```python
from engstellensim.env.env_wrapper import BottleneckEnvGym
from stable_baselines3 import PPO

env = BottleneckEnvGym(scenario)
model = PPO("MlpPolicy", env, ...)
model.learn(total_timesteps=100000)
model.save("my_agent.zip")

# Later:
model = PPO.load("my_agent.zip")
obs, _ = env.reset()
action, _ = model.predict(obs)
```

## Experiment Ergebnisse

**Scenario A (Baseline - Uniform)**:
```
FCFS: 4.60 avg delay (baseline)
EDD:  3.87 (-15.9%) ✓
MIP:  3.87 (converges to EDD)
RL:   2.27 (-41.4% on training seed)
```

**Scenario B (Mixed Deadlines)**:
```
FCFS: 3.93 avg delay
EDD:  2.53 (-35.6%) ✓✓
MIP:  2.53 (converges to EDD)
```

**Key Finding**: Deadline urgency (tight vs loose) drives strategy performance more than arrival patterns.

## Design-Prinzipien

- ✅ **Schlank**: Pure Python, keine SUMO/Flatland
- ✅ **Fair**: Alle Strategien auf identischem Environment
- ✅ **Deterministisch**: Reproducible with seed control
- ✅ **Testbar**: Pytest Suite (Env + Loader + Dispatcher)
- ✅ **Dokumentiert**: Comprehensive docstrings
- ✅ **Produktiv-reif**: Error handling, fallbacks, logging

## Testing

```bash
# All tests
pytest engstellensim/tests/ -v

# Specific test
pytest engstellensim/tests/test_env_basic.py::TestTrainStatusTransitions -v

# With coverage
pytest --cov=engstellensim engstellensim/tests/
```

**Status**: ✅ Tests lokal bestanden

## Reproduzierbarkeit

Alle Benchmark-Ergebnisse (A–L, verschiedene Strategien) können mit einem Befehl rekonstruiert werden:

```bash
python engstellensim/scripts/evaluate_all_benchmarks.py
```

Programmatic Szenarien A–H: `scenario_utils.py`.
Szenarien I–L: ausschließlich YAML-Dateien in `config/scenarios/`.
Seeds im Code und in Modellen dokumentiert (siehe `models/`).

## Dependencies

Minimal, production-ready:
- `numpy` - numerics
- `ortools` - MIP solver (optional für MIP strategy)
- `gymnasium` - RL environment interface (optional für RL)
- `stable-baselines3` - PPO algorithm (optional für RL)
- `pytest` - testing

## Code-Dokumentation

Jeder Ordner in `engstellensim/` enthält ein `ABOUT.md` mit detaillierter Beschreibung der Komponenten.

## AI-Transparenz

Wichtige Teile dieses Projekts wurden mit Unterstützung von Claude Sonnet 4.5 erstellt. Fachliche Verantwortung, Validierung und Auswahl der Experimente lagen beim Autor. Details zu Prompts und Review in `docs/AI_DOCUMENTATION.md`.

