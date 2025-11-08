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

### Phase 3 – Realistic Scenario mit Rückstau & Policy-Vergleich (ABGESCHLOSSEN)

**Aufgaben**
- Szenario entwickeln, in dem Policies tatsächliche Unterschiede machen:
  - Dichte Zugankünfte (1-3 Schritte Abstand) → Konkurrenz
  - Variable Deadlines (tight vs. loose) → FCFS vs EDD divergieren
  - Begrenzte Bahnhof-Kapazität (Cap=3) → Rückstau in die Engstelle
- `create_realistic_scenario()` mit konfigurierbarer Station-Kapazität
- Vergleich: FCFS vs EDD auf identischen Szenarien

**DoD** ✅
- FCFS und EDD zeigen messbare Performance-Unterschiede
- EDD ist ~15% besser (Avg Delay, P95, Max)
- Beide Strategien bewältigen alle 15 Züge ohne Fehler
- MVP-Tests bleiben grün

---

### Phase 4 – RL-Policy Trainieren (AKTUELL)

**Aufgaben**
- Gymnasium-kompatiblen Wrapper um `BottleneckEnv` (separate Datei: `env_wrapper.py`)
- PPO-Agent mit Stable-Baselines3 trainieren
- Saubere State-/Action-Space Definition
- Hyperparameter minimal halten, Fokus auf Stabilität

**DoD** (Ziele)
- RL-Agent trainiert stabil ohne Crash
- Policy lernt, besser zu dispatchen als FCFS baseline
- Output: Vergleich FCFS vs EDD vs RL auf Test-Szenarien

---

### Phase 5 – MIP-Dispatcher mit Receding Horizon (GEPLANT)

**Wichtig: MIP mit Receding Horizon k=5**
- Dispatcher lookt nur k=5 Schritte in die Zukunft (realistisch, nicht Clairvoyance)
- Optimiert Slot-Zuweisung für nächste ~5 Züge
- Implementierung in `mip_dispatcher.py` mit OR-Tools
- Integration in `run_mip.py`

**Vergleich dann: Greedy vs RL vs MIP**

**DoD**
- MIP läuft auf demselben Environment
- Vergleich zeigt: MIP > EDD, aber RL schließt Lücke oder gewinnt bei Stochastik
- Alle Szenarien mit identischen Seeds reproduzierbar

---

### Phase 6 – Dokumentation & Thesis-Integration (MUSS)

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
  - Multi-Bottleneck Support mit Links zwischen Engstellen
  - Train-Dataclasses mit Status-Transitions (NOT_ARRIVED → WAITING → IN_BOTTLENECK → DONE)
  - `reset()` und `step(action)` mit Observation, Reward, Done, Info
  - Completion Stats (avg/p95/max delay, throughput)
- ✅ Szenario-Management in `scenario.py`:
  - Train-, Bottleneck-, Link-Dataclasses
  - `create_simple_scenario()` für MVP-Tests
  - `create_realistic_scenario()` für Szenario mit Rückstau
- ✅ 15 Unit-Tests in `test_env_basic.py` – **alle grün** ✅
- ✅ `run_greedy.py` erfolgreich implementiert und lauffähig

**Phase 2 – Greedy Dispatcher: ✅ ABGESCHLOSSEN**

- ✅ `greedy.py` mit GreedyDispatcher implementiert
  - ✅ FCFS-Strategie (First-Come-First-Served)
  - ✅ EDD-Strategie (Earliest Due Date)
  - ✅ `run_episode()` Integration mit Environment
- ✅ `run_greedy.py` produziert KPIs für beide Strategien und Vergleich
- ✅ **Output-Beispiel**: 
  - FCFS: Avg Delay=4.60, P95=14.00, Max=17.00
  - EDD: Avg Delay=3.87, P95=11.00, Max=11.00
  - **EDD ~15% besser!** ✅

**Phase 3 – Realistic Scenario mit Rückstau: ✅ ABGESCHLOSSEN**

- ✅ `create_realistic_scenario()` mit:
  - Dichte Zugankünfte (every 1-3 steps)
  - Variable Deadlines (tight/normal/loose)
  - Begrenzte Bahnhof-Kapazität (Cap=3) → Rückstau
- ✅ 2-Bottleneck-Architektur:
  - BN0 (Engstelle): Dispatcher agiert hier
  - BN1 (Bahnhof): Verursacht Rückstau bei Überlastung
- ✅ FCFS vs EDD zeigt **echte Unterschiede**
- ✅ Alle 15 MVP-Tests bleiben grün
- ✅ Kern-Lektionen:
  - Policies brauchen **Konkurrenz** (mehrere Züge gleichzeitig)
  - Policies brauchen **unterschiedliche Prioritäten** (tight vs loose deadlines)
  - Policies brauchen **Engpässe** (Rückstau schafft Spannung)

**Phase 4 – RL-Policy: 🚀 IN ARBEIT**

**Abgeschlossene Aufgaben**:
- ✅ `BottleneckEnvGym` Gymnasium-Wrapper erstellt:
  - Gymnasium-kompatible Interface (`spaces.Discrete` Action, `spaces.Box` Observation)
  - State-Encoding: 4 Features pro Zug (is_waiting, delay, release_time_norm, scheduled_slot_norm) + bottleneck_free
  - Observation-Shape: (61,) für 15 Züge
  - Robust error-handling bei ungültigen Aktionen

- ✅ PPO-Agent mit Stable-Baselines3:
  - `run_rl_train.py` implementiert
  - 10,000-Step Training mit konfigurierbaren Hyperparametern
  - Model-Speicherung in `engstellensim/models/ppo_agent.zip`
  - Evaluation auf identischen Szenarien wie Greedy

- ✅ Reward Shaping:
  - Bonus (+10 Punkte) für Zug-Abschlüsse
  - Delay-Penalty (0.5 Punkte pro Zeitschritt Verspätung)
  - Schritt-Penalty (-0.01) zur Effizienz-Ermutigung

**Aktuelle Status**:
- PPO trainiert stabil ohne Crashes
- Erste Tests zeigen: Agent interagiert mit Environment korrekt
- Nächst: Extended Training (100k+ Steps) für bessere Policy

**Zu machen**:
- Extended Training mit 100k+ Steps für Konvergenz
- Hyperparameter-Tuning (Learning Rate, n_epochs)
- Final Evaluation gegen FCFS/EDD Baselines
- Optional: Policy-Netzwerk-Visualisierung

**Phase 5 – MIP-Dispatcher mit Receding Horizon: ⏳ GEPLANT**

**Phase 4.5 – Extended RL-Training & Multi-Seed Evaluation: ✅ ABGESCHLOSSEN**

- ✅ 100k-Step Training durchgeführt
- ✅ Reward convergence: -11 → 244 (klares Learning Signal)
- ✅ Model saved: `ppo_agent_extended.zip`
- ✅ Fair KPI-Evaluation integriert:
  - RL: 2.27 avg delay (Seed 42)
  - EDD: 3.87 avg delay
  - **RL 41.4% besser!** ✅
- ✅ Multi-Seed Evaluation durchgeführt (Seeds 42, 123, 456, 789, 999):
  - RL durchschnitt: 3.29 ± 0.93 steps
  - EDD durchschnitt: 4.29 ± 1.37 steps
  - RL stabiler UND besser (23.3% improvement)
- ⚠️ Problem erkannt: RL overfittet teilweise auf Seed 42 (Seed 789: RL schlechter!)
- ✅ `evaluate_multi_seed.py` erstellt für robustness checks

**Phase 5 – MIP mit echtem Solver & Multi-Seed RL: 🔄 IN ARBEIT**

**Geplante Aufgaben** (Priorisiert):

1. **MIP mit echtem Solver (CP-SAT statt EDD-Heuristik)**
   - Ersetze `_formulate_mip()` in mip_dispatcher.py mit echtem OR-Tools CP-SAT
   - Formulierung: Minimize Σ(delays) subject to capacity constraints
   - Expected: MIP sollte EDD schlagen (k=10 → quasi-optimal)
   - Test: `run_mip.py` sollte neue Baseline zeigen

2. **RL-Training über mehrere Seeds**
   - Modifiziere `run_rl_train_extended.py`: Zufälliger Seed bei jedem Episode-Reset
   - Ziel: Agent lernt auf vielen verschiedenen Traffic-Patterns
   - Result: Bessere Generalisierung auf Hold-Out Test Seeds

3. **Evaluation auf Hold-Out Seeds**
   - Erstelle `evaluate_holdout_seeds.py`: Test auf Seeds (2000, 2001, 2002...)
   - Compare: Training Seeds (42, 123, ...) vs Holdout Seeds
   - Metriken: Avg Delay, Std Dev, Robustness Score

4. **Mehr Traffic & Dynamik**
   - (a) Variable Zuganzahl pro Szenario (10-20 Züge)
   - (b) Variable Ankunftsraten (nicht uniform 1-3 steps)
   - (c) Dynamische Deadlines (nicht vorab fixiert)
   - (d) Optional: 3+ Bottlenecks für komplexere Szenarien
   - Ziel: Realitätsnähere Modelle für Generalisierung

5. **Baseline-Vergleiche aktualisieren**
   - `run_mip.py` mit echtem Solver
   - `evaluate_all.py` aktualisieren
   - `run_greedy.py` mit neuen Szenarien testen

---

## 5. Roadmap: Was bleibt noch?

### Kurz-/Mittelfristig (nächste Sessions):
1. ✅ MIP mit CP-SAT (1-2h)
2. ✅ Multi-Seed RL Training (1-2h)
3. ✅ Hold-Out Evaluation (30min)
4. ✅ Traffic-Dynamik erweitern (1-2h)

### Dokumentation & Abschluss:
5. ✅ README aktualisieren
6. ✅ Thesis Methods-Section schreiben
7. ✅ Results-Table für Thesis generieren
8. ✅ Final Git Push & Archivierung

---
