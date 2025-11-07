# Project Status – Engstellen-Dispatching Environment

## 1. Projektziel

Aufbau eines schlanken, gut kontrollierbaren Python-Environments zur Simulation von Engstellen-Dispatching im Schienenverkehr.

Zweck:
- Zentrale Leitstelle trifft in diskreten Zeitschritten Entscheidungen über die Nutzung einer Engstelle.
- Vergleich von:
  - Greedy-Heuristik,
  - Optimierungsbasiertem Dispatching (MIP),
  - Reinforcement-Learning-Policy.
- Klare, reproduzierbare KPIs zur Bewertung (Verspätungen, Durchsatz, Auslastung).

Kein Realnetz, kein SUMO, kein Flatland. Fokus: methodisch sauberes, fiktives, erklärbares Modell.

---

## 2. Zielarchitektur (Soll)

**Kernkomponenten**

- `BottleneckEnv` (Environment)
  - Diskrete Zeit.
  - Eine Engstelle mit Kapazität, Travel Time, Safety Margin.
  - Zug-Objekte mit Release Time, Sollzeit, Status.
  - Einheitliches Interface für alle Dispatching-Strategien.

- `Scenario`
  - Definition von Test-Szenarien (Zugmengen, Fahrpläne, Störungen optional).
  - Konfigurierbar (z.B. via YAML in `configs/scenarios/`).

- `Dispatchers`
  - `greedy.py`: einfache, deterministische Regeln (Baseline).
  - `mip_dispatcher.py`: Formulierung eines kurzfristigen Scheduling-Problems (Slot-Zuweisung).
  - `rl_agent.py`: optionaler Wrapper für RL-Training auf Basis des Environments.

- `Evaluation`
  - `kpi.py`: Kennzahlen:
    - mittlere Verspätung,
    - p95 Verspätung,
    - Anzahl bedienter Züge,
    - Auslastung der Engstelle,
    - verlorene Slots / Idle-Zeit.
  - `experiments.py`: definierte Experimente mit Seeds, Szenarien und Output.

- `Scripts`
  - `run_greedy.py`: führe Baseline-Simulation aus.
  - `run_mip.py`: führe MIP-Variante aus.
  - `run_rl_train.py`: trainiere RL-Agent (wenn Zeit und Scope es zulassen).

---

## 3. Phasenplan

### Phase 1 – Basisskelett & Env (MUSS)

**Aufgaben**
- Projektstruktur anlegen.
- `BottleneckEnv` minimal implementieren:
  - Züge,
  - Engstelle,
  - `reset()`, `step(action)`,
  - einfache Reward-Logik.
- Ein kleines, fixes Szenario implementieren.
- Basis-Tests (`tests/test_env_basic.py`).

**DoD**
- `run_greedy.py` kann ein Szenario mit fixer Policy durchlaufen.
- Alle Züge erreichen Status `done` oder Simulation endet sauber.
- Tests laufen grün.

---

### Phase 2 – Heuristische Dispatching-Strategien (MUSS)

**Aufgaben**
- In `dispatchers/greedy.py`:
  - FCFS-Strategie,
  - Earliest-Due-Date-Strategie.
- In `scripts/run_greedy.py`:
  - Auswahl der Strategie,
  - Ausgabe von Basis-KPIs.

**DoD**
- Mindestens zwei Heuristiken implementiert und vergleichbar.
- KPIs werden nach jedem Run berechnet.

---

### Phase 3 – MIP-basierte Dispatching-Strategie (SOLL)

**Aufgaben**
- Kurzhorizont-Optimierung:
  - Formuliere ein Slot-Zuweisungsproblem für wartende Züge (z.B. in den nächsten X Zeitschritten).
  - Implementierung in `mip_dispatcher.py` mit OR-Tools oder HiGHS.
- Integration in `run_mip.py`.

**DoD**
- MIP-Strategie läuft auf demselben Environment.
- Vergleich MIP vs. Heuristik anhand identischer Szenarien und Seeds.

---

### Phase 4 – RL-Policy (KANN, wenn Zeit)

**Aufgaben**
- Gymnasium-kompatiblen Wrapper um `BottleneckEnv` (separate Datei).
- PPO/DQN mit Stable-Baselines3 trainieren.
- Hyperparameter minimal halten, Fokus auf Stabilität.

**DoD**
- RL-Agent durchläuft Training ohne Crash.
- Policy performt mindestens auf Niveau der einfachsten Heuristik (oder wird klar dokumentiert, falls nicht).

---

### Phase 5 – Dokumentation & Thesis-Integration (MUSS)

**Aufgaben**
- `README.md`: Setup, Idee, Ablauf, Beispiele.
- `project_status.md`: laufend aktualisieren (dieses Dokument).
- Kurze Beschreibung im Thesis-Methodikteil:
  - Modellannahmen,
  - Engstelle,
  - Zeitdiskretisierung,
  - Strategien,
  - KPIs und Evaluationsdesign.

**DoD**
- Code und Dokumentation sind konsistent.
- Alle Annahmen sind explizit formuliert.
- Szenarien und Seeds sind so dokumentiert, dass Ergebnisse reproduzierbar sind.

---

## 4. Aktueller Status

**Phase 1 – Basisskelett & Env: ✅ ABGESCHLOSSEN**

- ✅ Projektstruktur vollständig aufgebaut
- ✅ `pyproject.toml` mit Dependencies erstellt (numpy, pytest, ortools)
- ✅ `BottleneckEnv` in `core_env.py` implementiert:
  - Diskrete Zeit mit Schrittweite dt
  - Engstelle (Capacity, Travel Time, Safety Margin)
  - Train-Dataclasses mit Status-Transitions (NOT_ARRIVED → WAITING → IN_BOTTLENECK → DONE)
  - `reset()` und `step(action)` mit Observation, Reward, Done, Info
  - Completion Stats (avg/p95/max delay, throughput)
- ✅ Szenario-Management in `scenario.py`:
  - Train- und Bottleneck-Dataclasses
  - `create_simple_scenario()` Funktion für reproduzierbare Test-Szenarien
- ✅ 15 Unit-Tests in `test_env_basic.py` – **alle grün** ✅
- ✅ `run_greedy.py` erfolgreich implementiert und lauffähig

**Phase 2 – Greedy Dispatcher: ✅ IN ARBEIT (Basis fertig)**

- ✅ `greedy.py` mit GreedyDispatcher implementiert
  - ✅ FCFS-Strategie (First-Come-First-Served)
  - ✅ EDD-Strategie (Earliest Due Date)
  - ✅ `run_episode()` Integration mit Environment
- ✅ `run_greedy.py` produziert KPIs für beide Strategien
- **Beispiel Output:** 15 Züge, alle pünktlich, durchschnittliche Verspätung 0.33 Schritte

**Nächste Schritte:**
- Phase 3: MIP-Dispatcher implementieren (OR-Tools)
- Phase 4: RL-Agent (optional, wenn Zeit)
- Phase 5: Thesis-Integration & Dokumentation

**Risiken (aktualisiert):**
- RL-Teil nur umsetzen, wenn MIP stabil läuft
- Timing-Semantik in BottleneckEnv ist geklärt (time++ am Anfang jedes Steps)

---
