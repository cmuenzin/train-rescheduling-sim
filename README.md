# Engstellen-Dispatching Environment

Kleines, stabiles Python-Environment zur Simulation von Engstellen-Dispatching im Schienenverkehr.

## Überblick

Modelliert ein fiktives Netz mit:
- **Einer Engstelle** (Bottleneck) mit Kapazität, Durchlaufzeit und Sicherheitsabstand
- **Mehreren Zügen** mit Release-Zeit (Ankunft am Approach) und Sollzeit (geplante Durchfahrt)
- **Diskreter Zeit** mit Zeitschritten
- **Zentraler Leitstelle**, die in jedem Schritt entscheidet, welcher wartende Zug die Engstelle passiert

## Ziel

Vergleich von Dispatching-Strategien:
1. **Greedy-Heuristik**: FCFS (First-Come-First-Served), EDD (Earliest Due Date)
2. **MIP-basiert**: Kurzfristige Optimierung (OR-Tools / HiGHS)
3. **Reinforcement Learning**: Policy via Stable-Baselines3 (optional)

Alle Strategien arbeiten auf demselben Environment → vergleichbar und reproduzierbar.

## Setup

### Voraussetzungen
- Python ≥ 3.10
- pip

### Installation

```bash
# Repository klonen oder lokales Projekt öffnen
cd /path/to/dispatchEnv

# Virtual Environment erstellen (optional, empfohlen)
python -m venv venv
source venv/bin/activate  # Linux/macOS
# oder
venv\Scripts\activate  # Windows

# Dependencies installieren
pip install -e .

# Für RL (optional, später):
pip install -e ".[rl]"
```

## Projektstruktur

```
engstellensim/
├── env/
│   ├── core_env.py          # BottleneckEnv (Kern-Simulator)
│   ├── scenario.py          # Train-, Scenario-Klassen
│   └── state_representation.py  # Optional: numerische Obs für RL
├── dispatchers/
│   ├── greedy.py            # Heuristische Strategien (FCFS, EDD)
│   ├── mip_dispatcher.py    # Optimierungsbasierte Strategie
│   └── rl_agent.py          # RL-Wrapper (später)
├── evaluation/
│   ├── kpi.py               # KPI-Berechnung
│   └── experiments.py       # Experiment-Definitions
├── configs/
│   └── scenarios/           # YAML-Szenarios (später)
├── scripts/
│   ├── run_greedy.py        # Baseline-Experimente
│   ├── run_mip.py           # MIP-Experimente
│   └── run_rl_train.py      # RL-Training (später)
└── tests/
    └── test_env_basic.py    # Pytest-Tests

pyproject.toml              # Projekt-Konfiguration
README.md                   # Diese Datei
```

## Schnellstart

### 1. Greedy Dispatcher testen

```bash
python -m engstellensim.scripts.run_greedy
```

**Output:**
- Zwei Strategien (FCFS, EDD) auf identischem Szenario mit Seed 42
- KPIs: durchschnittliche Verspätung, P95, max, Durchsatz

### 2. Tests ausführen

```bash
pytest engstellensim/tests/ -v
```

### 3. Eigenes Szenario erstellen

```python
from engstellensim.env.scenario import Scenario, Train, Bottleneck
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.dispatchers.greedy import GreedyDispatcher

# Züge definieren
trains = [
    Train(id=0, release_time=0, scheduled_slot=5),
    Train(id=1, release_time=3, scheduled_slot=8),
]

# Engstelle definieren
bottleneck = Bottleneck(capacity=1, travel_time=2, safety_margin=1)

# Szenario erstellen
scenario = Scenario(trains=trains, bottleneck=bottleneck, time_horizon=50)

# Environment + Dispatcher
env = BottleneckEnv(scenario)
dispatcher = GreedyDispatcher(env, strategy="edd")

# Simulieren
stats = dispatcher.run_episode()
print(stats)
```

## Kern-Konzepte

### BottleneckEnv

```python
env = BottleneckEnv(scenario)

# Episode starten
obs = env.reset()

# Schritt ausführen
action = train_id_to_dispatch  # oder None
obs, reward, done, info = env.step(action)

# Nach Episode: KPIs
stats = env.get_completion_stats()
```

**Observation (Dictionary):**
- `time`: Aktuelle Zeitschritte
- `bottleneck_free`: Boolean, ist Engstelle verfügbar?
- `waiting_trains`: Liste wartender Zug-IDs
- `train_info`: Info pro Zug (Status, Verspätung, etc.)

**Action:**
- `int` (Zug-ID) → Zug in Engstelle schicken
- `None` → keine Aktion, abwarten

**Reward:**
- +10 − delay*0.5 bei Zug-Vollendung
- −1 Penalty für Idle-Zeit (Engstelle frei, Züge warten)

### Train Status

```
NOT_ARRIVED → WAITING → IN_BOTTLENECK → DONE
```

- **NOT_ARRIVED**: Zug kommt noch nicht an (t < release_time)
- **WAITING**: Zug steht am Approach, ready für Engstelle
- **IN_BOTTLENECK**: Zug traversiert Engstelle (Dauer = travel_time)
- **DONE**: Zug hat Engstelle verlassen

### KPIs

Nach jeder Simulation:
- **avg_delay**: Durchschnittliche Verspätung (in Zeitschritten)
- **p95_delay**: 95%-Perzentil der Verspätungen
- **max_delay**: Maximale Verspätung
- **throughput**: Züge pro Zeitschritt
- **completed_trains**: Anzahl abgeschlossener Züge

## Design-Prinzipien

- **Schlank**: Keine externen Tools (SUMO, Flatland), reine Python-Simulation
- **Deterministisch**: Bei Seed ist Verhalten reproduzierbar
- **Vergleichbar**: Alle Strategien nutzen dasselbe Environment
- **Testbar**: Vollständige Unit-Tests, kleine Komponenten
- **Lesbar**: Klare Namen, minimale Komplexität

## Nächste Schritte

### Phase 2: MIP-Dispatcher (in Arbeit)
- Formulierung eines Slot-Zuweisungsproblems
- Integration mit OR-Tools oder HiGHS
- Script `run_mip.py`

### Phase 3: RL-Agent (optional)
- Gymnasium-Wrapper
- Training mit PPO
- Script `run_rl_train.py`

### Phase 4: Dokumentation & Thesis
- Methoden-Beschreibung
- Experimental Setup
- Ergebnisse

## Lizenz

(TBD)

## Kontakt

(TBD)
