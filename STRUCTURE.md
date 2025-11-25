# Projektstruktur

Dieser Dokument beschreibt die Organisation des DispatchEnv-Repositories.

## Verzeichnisstruktur

```
dispatchEnv/
├── engstellensim/              # Hauptpaket
│   ├── env/                    # Simulationsumgebung
│   ├── dispatchers/            # Dispatching-Strategien
│   ├── evaluation/             # Evaluation & KPIs
│   ├── scripts/                # Ausführbare Scripte
│   └── tests/                  # Unit Tests
├── docs/                       # Dokumentation
├── results/                    # Evaluation Ergebnisse
├── requirements.txt            # Dependencies
└── pyproject.toml             # Projekt-Konfiguration
```

## Verzeichnisbeschreibungen

### `engstellensim/`
Hauptpaket mit allen Kernkomponenten der Simulation.

### `engstellensim/env/`
Simulationsumgebung und Szenario-Definitionen.
- **core_env.py**: BottleneckEnv – Kern-Simulator mit diskreter Zeitsimulation
- **scenario.py**: Szenario-Definitionen (A-L), Train/Bottleneck-Klassen
- **env_wrapper.py**: Gymnasium-Interface für RL-Integration
- **state_representation.py**: Numerische State-Repräsentationen

### `engstellensim/dispatchers/`
Implementierungen der Dispatching-Strategien.
- **greedy.py**: FCFS & EDD Heuristiken
- **mip_dispatcher.py**: MIP mit Receding Horizon (OR-Tools)
- **rl_agent.py**: PPO RL-Agent (Stable-Baselines3)

### `engstellensim/evaluation/`
Evaluation-Framework und KPI-Berechnungen.
- **kpi.py**: KPI-Definitionen (avg_delay, p95, max_delay, etc.)
- **experiments.py**: Experiment-Definitionen und Batch-Evaluation

### `engstellensim/scripts/`
Ausführbare Scripte für Evaluation und Training.

**Hauptscripte:**
- **evaluate_all_benchmarks.py**: Vollständige Benchmark-Suite (36 klassische Evaluationen)
- **evaluate_multi_seed.py**: Multi-Seed RL Evaluation (60 RL Evaluationen)
- **generate_thesis_outputs.py**: Thesis-fertige Ausgaben generieren

**Einzelne Strategien:**
- **run_greedy.py**: FCFS/EDD auf Szenario ausführen
- **run_mip.py**: MIP auf Szenario ausführen
- **run_rl_train.py**: RL-Agent trainieren

**Utility:**
- **scenario_utils.py**: Zentrale Szenario-Factory

### `engstellensim/tests/`
Unit Tests für alle Komponenten.
- **test_env_basic.py**: Basis-Tests für BottleneckEnv (15 Tests)

### `docs/`
Umfassende Dokumentation.
- **THESIS_READY/**: Thesis-fertige Kapitel und Tabellen
- **SCENARIOS.md**: Detaillierte Szenario-Beschreibungen
- **REPRODUCIBILITY.md**: Reproduzierbarkeit-Anleitung
- **AI_DOCUMENTATION.md**: AI-Generierung Dokumentation

### `results/`
Evaluationsergebnisse im CSV-Format.
- **benchmark_results.csv**: Alle 96 Evaluationen
- **scenario_*.csv**: Pro-Szenario Details

## Dateikonventionen

- **Python-Module**: `snake_case.py`
- **Klassen**: `PascalCase`
- **Funktionen**: `snake_case()`
- **Konstanten**: `UPPER_SNAKE_CASE`

## Abhängigkeiten

Siehe `requirements.txt` für vollständige Abhängigkeiten.

**Kern:**
- numpy (≥1.24.0)
- pytest (≥7.0.0)

**Optional:**
- ortools (≥9.7.0) – für MIP
- stable-baselines3 (≥2.0.0) – für RL
- gymnasium (≥0.28.0) – für RL

## Installation

```bash
pip install -r requirements.txt
```

## Testing

```bash
pytest engstellensim/tests/ -v
```
