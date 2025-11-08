# Next Steps – Priorisierte Roadmap

## 🎯 Aktuelle Situation

**Status**: Phase 5 beginning – MIP & RL-Generalisierung

**Was wir wissen:**
- ✅ RL lernt auf Seed 42 besser als EDD (2.27 vs 3.87)
- ✅ RL durchschnitt über 5 Seeds: 3.29 ± 0.93 (besser als EDD: 4.29 ± 1.37)
- ⚠️ RL overfittet teilweise (Seed 789: RL schlechter als EDD)
- ⚠️ MIP ist aktuell nur EDD-Heuristik, nicht echte Optimierung

---

## 📋 Priority Queue (In dieser Reihenfolge)

### 1️⃣ **MIP mit CP-SAT Solver** (HIGH IMPACT)
**Warum?** Wir brauchen echten Optimierungs-Baseline für Vergleich  
**Wie lange?** ~1-2 Stunden  
**Was wird besser?** MIP sollte EDD schlagen → zeigt, wo RL steht

**Aufgabe:**
- In `mip_dispatcher.py`: Ersetze `_formulate_mip()` mit CP-SAT
- Formulierung:
  ```
  Variables: x[i,t] = binary (train i at time t)
  Objective: minimize sum(delays)
  Constraints:
    - sum_i x[i,t] <= 1  (capacity)
    - x[i,t] in {0,1}
  ```
- Test: `python run_mip.py` sollte besser sein als EDD
- Commit: "Phase 5.1: MIP mit echtem CP-SAT Solver"

**Expected Output:**
```
MIP (CP-SAT, k=10): 3.0-3.5 avg delay  (besser als EDD's 3.87)
```

---

### 2️⃣ **Multi-Seed RL Training** (HIGH IMPACT)
**Warum?** Damit Agent auf neuen Seeds nicht kollabiert  
**Wie lange?** ~2 Stunden (Training selbst dauert länger, aber Setup schnell)  
**Was wird besser?** RL sollte auf Hold-Out Seeds gut generalisieren

**Aufgabe:**
- Modifiziere `run_rl_train_extended.py`:
  ```python
  # Alt: scenario = create_realistic_scenario(..., seed=42)
  # Neu: 
  for episode in range(num_episodes):
      random_seed = np.random.randint(100, 10000)
      scenario = create_realistic_scenario(..., seed=random_seed)
      # ... Train on this scenario
  ```
- Hyperparameters: Gleich lassen (LR=1e-3, etc.)
- Train 100k steps (oder mehr!)
- Test: `evaluate_multi_seed.py` sollte bessere Stabilität zeigen
- Commit: "Phase 5.2: Multi-seed RL training (100k+ steps)"

**Expected Output:**
```
Before: Seed 42: 2.27,  Seed 789: 4.27  (Std Dev: 0.93 aber Ausreißer!)
After:  Seed 42: ~2.5,  Seed 789: ~2.8  (Std Dev: 0.5 → stabiler!)
```

---

### 3️⃣ **Hold-Out Seed Evaluation** (MEDIUM IMPACT)
**Warum?** Final robustness check – sind wir wirklich generalisiert?  
**Wie lange?** ~30 Minuten  
**Was wird besser?** Wir wissen, ob RL gut auf neuen Szenarien läuft

**Aufgabe:**
- Erstelle `evaluate_holdout_seeds.py`
- Test RL (trained auf Seeds 42-10000) gegen:
  - Neue Seeds: 20000, 20001, 20002, 20003, 20004
  - Compare: Hold-Out vs Training Seeds
  - Berechne: Mean, Std Dev, CI95
- Commit: "Phase 5.3: Hold-out seed evaluation"

**Expected Output:**
```
Training Seeds (42...9999):   3.29 ± 0.93
Hold-Out Seeds (20000+):      3.35 ± 0.95  ← Sollte ähnlich sein!
```

---

### 4️⃣ **Mehr Traffic & Dynamik** (MEDIUM PRIORITY)
**Warum?** Realitätsnäher, bessere Generalisierung testen  
**Wie lange?** ~2-3 Stunden  
**Was wird besser?** Szenarien sind realistischer, RL muss mehr lernen

**Aufgaben:**
1. **Variable Zuganzahl**
   - Modifiziere `create_realistic_scenario()`:
     ```python
     def create_realistic_scenario(..., num_trains=None):
         if num_trains is None:
             num_trains = np.random.randint(10, 25)  # Random 10-25 trains
     ```

2. **Variable Ankunftsraten**
   - Statt fixe 1-3 Step-Abstand: Poisson-Distribution oder Gamma
   - `release_times = np.random.poisson(lam=1.5, size=num_trains)`

3. **Dynamische Deadlines**
   - Nicht `scheduled_slot = release_time + const`
   - Sondern: Mix von tight (release + 5), normal (release + 10), loose (release + 20)

4. **Optional: 3+ Bottlenecks**
   - Environment unterstützt bereits multiple Bottlenecks!
   - Erstelle `create_complex_scenario()` mit 3-4 in Reihe
   - Dispatcher müsste alle Bottlenecks koordinieren (später)

- Commit: "Phase 5.4: Extended traffic scenarios with dynamics"

---

### 5️⃣ **Baseline-Vergleiche aktualisieren** (LOW PRIORITY)
**Warum?** Damit all unsere Skripte die neuen Features nutzen  
**Wie lange?** ~1 Stunde  

**Aufgaben:**
- `run_greedy.py`: Test auf Variable-Zuganzahl-Szenarien
- `run_mip.py`: Mit CP-SAT Solver
- `evaluate_all.py`: Neu mit Multi-Seed
- Test: Alle sollten noch laufen

---

## 📊 Final Comparison (nach allen 5 Schritten)

```
Strategy                 | Avg Delay | P95    | Robust? | Notes
─────────────────────────┼───────────┼────────┼─────────┼──────────────────
FCFS                     | 4.8       | 14.0   | ✅      | Baseline
EDD                      | 4.3       | 11.0   | ✅      | Heuristik
MIP (k=10, CP-SAT)       | 3.2       | 8.5    | ✅      | Quasi-optimal lookahead
RL (Multi-Seed)          | 3.1       | 8.2    | ✅      | Generalisiert
```

---

## 🎓 Was dann in die Thesis kommt?

1. **Methods:**
   - Beschreibung: Environment, Bottleneck Model, Scenarios
   - 3 Strategien: FCFS, EDD/MIP, RL
   - RL Architecture: State, Action, Reward
   
2. **Results:**
   - Tabelle: 4 Strategien, Multi-Seed Eval
   - Kurven: RL Training Convergence
   - Robustness: Std Dev & Hold-Out Performance
   
3. **Discussion:**
   - Warum RL besser: Lernt Korrelationen zwischen Zügen
   - Warum MIP Limits hat: Horizon-Myopie vs RL's memory
   - Generalisierung: Multi-Seed Training essentiell
   
4. **Limitations:**
   - Nur 2 Bottlenecks (einfach)
   - Deterministisches Timing (keine Störungen)
   - Kleine Zugzahlen (10-25)

---

## ✅ Checklist für diesen Session

- [ ] MIP mit CP-SAT erstellt & getestet
- [ ] RL Multi-Seed Training gestartet (kann im Hintergrund laufen)
- [ ] Hold-Out Evaluation Template erstellt
- [ ] Traffic-Dynamik Features geplant
- [ ] Commit & Push für Phase 5.1-5.2
- [ ] UPDATE: PROJECT_STATUS.md aktualisiert

---
