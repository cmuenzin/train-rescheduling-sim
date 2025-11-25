# Benchmark Results

Dieses Verzeichnis enthält alle Evaluationsergebnisse im CSV-Format.

## Dateien

### `benchmark_results_all.csv`
**Kombinierte Ergebnisse aller Evaluationen**
- 29 Zeilen (23 Scenario A + 3 Scenario B + 3 Scenario H)
- Enthält alle KPIs für jede Strategy×Scenario×Seed Kombination

**Spalten:**
- `scenario`: A, B, oder H
- `strategy`: FCFS, EDD, MIP, RL-Baseline, RL-Conservative, RL-Aggressive, RL-Curriculum
- `seed`: 42, 123, 456, 789, 999 (RL multi-seed), 42 (Classical single-seed)
- `avg_delay`: Durchschnittliche Verspätung (Minuten)
- `p95_delay`: 95. Perzentil der Verspätung (Minuten)
- `max_delay`: Maximale Verspätung (Minuten)
- `completion_rate`: Anteil erfolgreich fertiggestellter Züge (0.0-1.0)
- `utilization`: Auslastung der Engstelle (0.0-1.0)
- `last_exit_time`: Zeitpunkt des letzten Ausfahrens (Schritte)

### `scenario_a_results.csv`
**Scenario A (Baseline) – 23 Evaluationen**
- 15 Züge, uniforme Ankünfte, uniforme Deadlines
- FCFS, EDD, MIP (seed=42)
- 4 RL-Strategien × 5 Seeds = 20 RL-Evaluationen

### `scenario_b_results.csv`
**Scenario B (Mixed Deadlines) – 3 Evaluationen**
- 15 Züge, uniforme Ankünfte, bimodale Deadlines
- FCFS, EDD, MIP (seed=42)
- RL nicht evaluiert (nur auf A, B, H trainiert/getestet)

### `scenario_h_results.csv`
**Scenario H (RL Training) – 3 Evaluationen**
- 15 Züge, Poisson-Ankünfte, bimodale Deadlines
- FCFS, EDD, MIP (seed=42)
- RL primär auf diesem Szenario trainiert

## Verwendung

### In Python
```python
import pandas as pd

# Alle Ergebnisse laden
df = pd.read_csv('results/benchmark_results_all.csv')

# Filtern nach Strategie
edd_results = df[df['strategy'] == 'EDD']

# Durchschnitt über Seeds
rl_avg = df[df['strategy'].str.startswith('RL')].groupby('strategy').mean()
```

### In Excel/Google Sheets
Einfach CSV-Dateien öffnen und analysieren.

## Reproduktion

Diese Ergebnisse wurden generiert mit:

```bash
python -m engstellensim.scripts.export_results_to_csv
```

Die Rohdaten stammen aus:
```bash
python -m engstellensim.scripts.evaluate_all_benchmarks
```

## Hinweise

- **Classical Strategies** (FCFS, EDD, MIP): Nur seed=42, da deterministisch
- **RL Strategies**: Multi-seed (42, 123, 456, 789, 999) für Robustness-Analyse
- **completion_rate < 1.0**: Einige RL-Evaluationen erreichten nicht 100% Completion
- **avg_delay**: Nur über completed trains berechnet (siehe Thesis Diskussion)

## Thesis-Referenz

Diese Daten sind Teil der Bachelorarbeit:
> Münzinger, C. (2025). Vergleich von Dispatching-Strategien für Engstellen 
> im Schienenverkehr. Rheinische Fachhochschule Köln.

Vollständige Analyse siehe: `docs/THESIS_READY/RESULTS_FINAL.md`
