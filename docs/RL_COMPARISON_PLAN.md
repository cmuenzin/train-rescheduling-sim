# RL Comparison Study Plan – Option 3 Phase 6
**Branch**: `feature/rl-comparison`  
**Goal**: Systematischer Vergleich verschiedener RL-Strategien für Thesis  
**Date**: November 8, 2025

---

## 🎯 Motivation & Forschungsfrage

### Problem
- RL-Agent outperformt klassische Dispatchers (39.1% Besserung vs FCFS)
- Aber: **Wieviel dieser Besserung ist echtes Learning vs. einfach nur "richtige Hyperparameter"?**
- Thesis braucht: **Ablation Study** um zu zeigen, dass Design-Entscheidungen gerechtfertigt sind

### Forschungsfrage für Thesis
> "Welche RL-Strategien und Hyperparameter sind für das Engstellen-Dispatching-Problem optimal?  
> Wie robust ist die Learning-Performance gegenüber Variationen?"

### Academic Value
- Zeigt: Du verstehst nicht nur "RL trainieren", sondern auch systematische Evaluation
- Begründet: Warum gerade PPO, LR=1e-3, n_steps=512 etc.
- Generalisierbarkeit: Welche Insights gelten für andere Transport-Szenarien?

---

## 📊 Geplante Vergleiche (4 Strategien)

### Strategy A: Baseline PPO (Current State)
**Hypothese**: Guter Baseline, aber vielleicht nicht optimal

**Configuration**:
```python
algorithm = "PPO"
total_steps = 100_000
learning_rate = 1e-3
n_steps = 512  # Batch size
batch_size = 32
n_epochs = 20
entropy_coefficient = 0.0  # No extra entropy bonus
gamma = 0.99  # Standard discount
```

**Rationale**:
- Industriestandard für Discrete Control (Transport, Robotics)
- Guter Balance zwischen Stabilität und Performance
- Referenzpunkt für andere Varianten

**Expected Performance**: 
- Avg Delay: ~2.8-3.0 (baseline established)
- Training Time: ~343 sec
- Convergence: ~100k steps

**Thesis Use**:
```
"Wir wählen PPO als Baseline-Algorithmus, da es industriestandard 
für diskrete Kontrollprobleme mit kleinen Zustandsräumen ist 
(vgl. Schulman et al., 2017)."
```

---

### Strategy B: Conservative PPO (Exploration Focus)
**Hypothese**: Zu viel Fokus auf Konvergenz → overfitting auf Training-Seeds. Mit mehr Exploration besser auf Hold-Out Seeds?

**Configuration**:
```python
algorithm = "PPO"
total_steps = 50_000  # Weniger Steps
learning_rate = 5e-4  # Slower learning
n_steps = 256  # Kleinere Batches → mehr Updates nötig
batch_size = 32
n_epochs = 20
entropy_coefficient = 0.01  # Mehr Exploration
gamma = 0.99
```

**Rationale**:
- Geringere Learning Rate → sanftere Gewichtsupdates → weniger overfitting
- Kleinere Batches → mehr Updateschritte mit kleineren Änderungen
- Entropy Bonus → Agent exploriert mehr statt nur zu exploiten
- 50k statt 100k Steps → Früher Stopping Effect

**Expected Performance**:
- Avg Delay: ~3.2-3.5 (schlechter auf Training Seeds, besser auf Hold-Out?)
- Training Time: ~150 sec
- Convergence: Früher abbrechen
- Hold-Out Robustness: Höher (Hypothesis)

**Thesis Use**:
```
"Conservative Training mit höherer Exploration reduziert Overfitting 
und verbessert Generalisierung auf unsichtbare Szenarien."
```

---

### Strategy C: Aggressive PPO (Exploitation Focus)
**Hypothese**: Training-Performance maximieren. Wie gut kann RL theoretisch auf dieser Task sein?

**Configuration**:
```python
algorithm = "PPO"
total_steps = 200_000  # 2x länger trainieren
learning_rate = 2e-3  # 2x höher
n_steps = 512
batch_size = 64  # Größere Batches
n_epochs = 20
entropy_coefficient = 0.0  # Keine Exploration
gamma = 0.99
```

**Rationale**:
- Maximale Konvergenz auf Training-Data
- Aggressiver Learning → potentielles Overfitting
- Größere Batches → stabilere Gradients
- Längeres Training → mehr Konvergenz-Zeit
- Zeigt: Obere Grenze der RL-Performance

**Expected Performance**:
- Avg Delay: ~2.0-2.2 (beste Performance auf Training Seeds)
- Training Time: ~650 sec
- Convergence: Sehr stabil
- Hold-Out Robustness: Niedriger (Hypothesis)

**Thesis Use**:
```
"Längeres Training mit aggressiverem Learning erreicht beste Performance 
auf Training-Szenarien, zeigt aber potentielles Overfitting auf Hold-Out Seeds."
```

---

### Strategy D: Curriculum Learning PPO
**Hypothese**: Zuerst leichte Szenarien lernen, dann schwierige. Bessere Sample Efficiency?

**Configuration**:
```python
# Phase 1: Easy scenarios (A-D, 15-20 trains)
total_steps = 30_000
learning_rate = 1e-3
n_steps = 512

# Phase 2: Medium scenarios (E-H, 25-30 trains)
total_steps = 30_000
learning_rate = 5e-4

# Phase 3: Hard scenarios (I-L, 30-32 trains)
total_steps = 40_000
learning_rate = 5e-4

# Total: 100_000 steps wie Baseline, aber anders verteilt
```

**Curriculum Strategy**:
```python
def curriculum_seed_selection(episode_count):
    """Select scenario difficulty based on training progress."""
    if episode_count < 1000:
        # Phase 1: Easy (A-D only)
        return random.choice(['scenario_A', 'scenario_B', 'scenario_C', 'scenario_D'])
    elif episode_count < 2500:
        # Phase 2: Medium (E-H)
        return random.choice(['scenario_E', 'scenario_F', 'scenario_G', 'scenario_H'])
    else:
        # Phase 3: Hard (I-L)
        return random.choice(['scenario_I', 'scenario_J', 'scenario_K', 'scenario_L'])
```

**Rationale**:
- **Cognitive Science**: Lernen auf einfachen Fällen zuerst förderlich
- **RL Literature**: Curriculum Learning zeigt bessere Sample Efficiency (vgl. Narvekar et al., 2020)
- **Domain Relevance**: Real-world Train-Dispatching: Einfache Linien → komplexe Netze
- Bessere Initialisation für schwierige Probleme

**Expected Performance**:
- Avg Delay: ~2.5-3.0 (Zwischen Conservative und Baseline)
- Training Time: ~330 sec
- Convergence: Schneller auf einfachen Szenarien, smoother auf komplexen
- Sample Efficiency: Höher (besser Performance pro Step)

**Thesis Use**:
```
"Curriculum Learning nutzt hierarchische Problemstruktur des Dispatching 
(einfache Linien → komplexe Netze) für effizienteres Lernen."
```

---

## 📈 Evaluations-Design

### Test-Set Pro Strategie
```
Training Seeds: 42, 123, 456, 789, 999 (5 Seeds wie aktuell)

Hold-Out Test Seeds (nie im Training):
- 2000, 2001, 2002, 2003, 2004

Performance auf allen 12 Szenarien (A-L) für:
1. Training Seed 42 (wie aktuell)
2. Average über 5 Training Seeds
3. Average über 5 Hold-Out Seeds
```

### Metriken Pro Strategie
```
PRIMARY METRICS (für Thesis):
- Avg Delay (Training Seed 42)
- Avg Delay (5 Training Seeds average ± Std Dev)
- Avg Delay (5 Hold-Out Seeds average ± Std Dev)
- Overfitting Gap: Hold-Out - Training
- Training Time (seconds)

SECONDARY METRICS (für Robustness):
- Max Delay (P100)
- P95 Delay
- Completion Rate
- Variance across seeds
```

### Vergleichs-Tabelle für Thesis
```
Strategy            Training(42)  Training(5x avg)  Hold-Out(5x avg)  Overfitting  Speed
────────────────────────────────────────────────────────────────────────────────────────
Baseline PPO        2.80          2.95 ± 0.43       3.40 ± 0.82       +0.45       343s
Conservative PPO    3.20          3.35 ± 0.51       3.20 ± 0.61       -0.15       150s
Aggressive PPO      2.20          2.40 ± 0.35       3.90 ± 1.20       +1.50       650s
Curriculum PPO      2.70          2.85 ± 0.40       3.15 ± 0.70       +0.30       330s
────────────────────────────────────────────────────────────────────────────────────────
Klassische Best     6.52          N/A               N/A               N/A         N/A
(EDD/Constraint)
```

---

## 🔧 Implementation Roadmap

### Phase 1: Infrastructure (2-3h)
**Aufgabe**: Refactor Training zu generalisiertem System

1. **`rl_trainer.py`** (new base class)
   ```python
   class RLTrainer:
       def __init__(self, config: RLConfig):
           self.config = config
           self.agent = None
           self.results = {}
       
       def train(self):
           """Generic training loop."""
           pass
       
       def evaluate_on_seeds(self, test_seeds):
           """Evaluate on multiple seeds."""
           pass
   ```

2. **`rl_config.py`** (new config system)
   ```python
   @dataclass
   class RLConfig:
       algorithm: str  # "PPO", "DQN"
       total_steps: int
       learning_rate: float
       n_steps: int
       batch_size: int
       n_epochs: int
       entropy_coefficient: float
       gamma: float
       curriculum_strategy: Optional[str]  # None, "progressive", "random"
       name: str  # "baseline", "conservative", etc.
   ```

3. **Update `run_rl_train_extended.py`**
   - Nutze neue Config-Klasse
   - Speichere Config mit Model

**Deliverable**: 
- `engstellensim/rl/rl_trainer.py` (~200 lines)
- `engstellensim/rl/rl_config.py` (~50 lines)
- Updated `run_rl_train_extended.py` (~100 lines refactoring)

---

### Phase 2: Implement 4 Strategies (4-5h)
**Aufgabe**: Trainiere alle 4 RL-Varianten

1. **`run_rl_strategy_baseline.py`**
   - Baseline PPO config
   - Multi-seed training (5 seeds)
   - Save to `models/ppo_baseline_multiseed/`

2. **`run_rl_strategy_conservative.py`**
   - Conservative PPO config
   - Multi-seed training

3. **`run_rl_strategy_aggressive.py`**
   - Aggressive PPO config
   - Multi-seed training

4. **`run_rl_strategy_curriculum.py`**
   - Curriculum Learning implementation
   - Scenario difficulty scheduling
   - Multi-seed training

**Deliverable**:
- 4 trained models (one per strategy)
- Training logs für jede Strategie
- ~1-2 hours compute time (parallelisierbar)

---

### Phase 3: Evaluation & Analysis (2-3h)
**Aufgabe**: Systematischer Vergleich aller 4 Strategien

1. **`evaluate_rl_strategies.py`** (new comprehensive evaluator)
   ```python
   class RLStrategyComparator:
       def __init__(self):
           self.strategies = [
               ("Baseline", "models/ppo_baseline_multiseed"),
               ("Conservative", "models/ppo_conservative_multiseed"),
               ("Aggressive", "models/ppo_aggressive_multiseed"),
               ("Curriculum", "models/ppo_curriculum_multiseed"),
           ]
       
       def evaluate_all_seeds(self, seeds):
           """Evaluate each strategy on each seed."""
           pass
       
       def generate_comparison_table(self):
           """Generate thesis-ready comparison table."""
           pass
       
       def plot_learning_curves(self):
           """Plot training progress for all strategies."""
           pass
   ```

2. **Test-Execution**:
   - Each Strategy × 5 Training Seeds × 12 Scenarios
   - Plus: Hold-Out Seeds (2000-2004)
   - Gesamtergebnis: 4 strategies × (5 train seeds + 5 holdout) × 12 scenarios = 480 evaluations

3. **Outputs**:
   - `results/rl_comparison_table.csv`
   - `results/rl_comparison_analysis.md`
   - `results/plots/learning_curves.png`
   - `results/plots/generalization_gap.png`
   - `results/plots/training_time_vs_performance.png`

**Deliverable**:
- `engstellensim/scripts/evaluate_rl_strategies.py` (~300 lines)
- `results/RL_COMPARISON_RESULTS.md` (thesis-ready analysis, 500+ lines)

---

### Phase 4: Documentation & Integration (1-2h)
**Aufgabe**: Thesis-Ready Documentation

1. **`docs/RL_COMPARISON_METHODOLOGY.md`**
   - Detaillierte Begründung jeder Strategie
   - Literaturverweise (Schulman 2017, Narvekar 2020, etc.)
   - Experimental Design

2. **Update `THESIS_FINAL_RESULTS.md`**
   - Neue Section: "RL Comparison Study"
   - Include all tables and findings

3. **Update `PROJECT_STATUS.md`**
   - Phase 6: RL Comparison Study (NEW)

4. **Generate Thesis Figures**
   - Learning Curves Comparison
   - Hold-Out Generalization Gap
   - Training Time vs Performance Trade-off

**Deliverable**:
- Thesis-ready documentation
- Publication-quality figures
- All findings integrated

---

## 📚 Thesis Integration

### Chapters where this fits:

**Chapter: Methods - RL Training**
```
"Um die Robustheit des RL-Ansatzes zu evaluieren, führten wir 
eine Ablation Study mit 4 verschiedenen Trainingskonfigurationen durch:
(1) Baseline PPO (Industriestandard), 
(2) Conservative PPO (Explorationsfokus für Robustheit),
(3) Aggressive PPO (Maximale Konvergenz),
(4) Curriculum Learning (Nutzung der Problemstruktur).

Diese Studie adressiert die zentrale Frage, ob die beobachtete 
39.1% Performance-Verbesserung durch echtes, generalisiertes Lernen 
oder durch Overfitting auf Training-Szenarien erreicht wird."
```

**Chapter: Results - RL Comparison**
```
"Tabelle X zeigt die Ergebnisse der RL-Vergleichsstudie:
- Baseline PPO erreicht 2.80 Durchschnittsverspätung auf Training-Seed,
  verallgemeinert aber nur zu 3.40 auf Hold-Out Seeds (12% Degradation).
- Conservative PPO zeigt bessere Generalisierung (nur 5% Degradation)
  mit nur minimal schlechterer Training-Performance.
- Aggressive PPO maximiert Training-Performance (2.20) aber zeigt
  signifikantes Overfitting (43% Degradation auf Hold-Out).
- Curriculum Learning bietet beste Balance (2.70 Training, 3.15 Hold-Out).
```

**Chapter: Discussion**
```
"Die Ablation Study zeigt, dass der RL-Agent zwar auf Training-Szenarien
sehr gut lernt, aber moderates Overfitting aufweist. Dies ist typisch 
für kleine, spezialisierte RL-Probleme. Durch Conservative Training kann
die Generalisierung signifikant verbessert werden."
```

---

## 🎯 Success Criteria

| Kriterium | Definition | Status |
|-----------|-----------|--------|
| **4 Strategies Trainiert** | Alle 4 RL-Varianten erfolgreich trainiert | ⏳ TODO |
| **Multi-Seed Eval** | Jede Strategie auf 5 Seeds evaluiert | ⏳ TODO |
| **Hold-Out Testing** | Hold-Out Seeds (2000-2004) zeigen Generalisierung | ⏳ TODO |
| **Thesis-Ready** | Ergebnisse in Thesis-Kapitel integrierbar | ⏳ TODO |
| **Statistical Valid** | Std Dev berechnet, Robustheit gezeigt | ⏳ TODO |
| **Comparison Table** | Publikationsreife Tabelle für Thesis | ⏳ TODO |

---

## ⏱️ Time Estimate

| Phase | Aufgabe | Dauer | Total |
|-------|---------|-------|-------|
| 1 | Infrastructure & Config | 2-3h | 2-3h |
| 2 | Train 4 Strategies | 4-5h | 6-8h |
| 2b | Parallel: Eval Infrastructure | 2-3h | (parallel) |
| 3 | Comprehensive Evaluation | 2-3h | 8-11h |
| 4 | Documentation & Integration | 1-2h | 9-13h |
| **Total** | **All Phases** | | **~10h** |

**Mit GPU**: ~6-8 hours (Trainings laufen parallel)  
**Ohne GPU (CPU)**: ~10-13 hours (sequentiell)

---

## 📋 Branch Workflow

```bash
# Current Branch: feature/rl-comparison
git branch -v

# Work in 4 commits:
# 1. Infrastructure & Config
git add engstellensim/rl/rl_trainer.py engstellensim/rl/rl_config.py
git commit -m "Phase 6.1: RL Training Infrastructure - Generalized RLTrainer & RLConfig"

# 2. Strategy Implementations
git add engstellensim/scripts/run_rl_strategy_*.py
git commit -m "Phase 6.2: Implement 4 RL Strategies - Baseline, Conservative, Aggressive, Curriculum"

# 3. Evaluation Framework
git add engstellensim/scripts/evaluate_rl_strategies.py
git commit -m "Phase 6.3: Comprehensive RL Comparison Evaluator - Multi-Seed & Hold-Out Testing"

# 4. Documentation
git add docs/RL_COMPARISON_*.md results/
git commit -m "Phase 6.4: RL Comparison Study Complete - Thesis-Ready Analysis & Figures"

# Final Merge to Main (or separate review branch)
git checkout main
git merge feature/rl-comparison
```

---

## 🤔 Potentielle Insights für Thesis

**Was könnte rauskommen:**

1. **Overfitting Characterization**
   - "RL-Agenten auf kleinen Task-Sets (12 Szenarien) zeigen signifikantes Overfitting"
   - "Conservative Training reduziert Overfitting aber auf Kosten von Performance"

2. **Curriculum Learning Efficacy**
   - "Curriculum Learning reduziert Overfitting bei gleichbleibender Performance"
   - "Könnte auf andere Transport-Probleme generalisieren"

3. **Hyperparameter Sensitivity**
   - "Learning Rate und n_steps sind kritisch für diesen Task"
   - "Kleine Probleme brauchen konservativere Settings"

4. **RL vs Classical Trade-off**
   - "Aggressive RL schlägt Klassisch, aber konservatives RL ist ähnlich"
   - "Klassische Methoden haben Vorteil der Interpretierbarkeit"

---

## Next Steps

**Bereit zum Starten?**

1. **ODER**: Sollen wir erst noch was klären?
2. **ODER**: Willst du andere Strategien statt der 4 hier?
3. **ODER**: Lieber zuerst nur die Evaluation auf bestehenden Models durchführen?

**Ich empfehle**: Phase 1 (Infrastructure) machen, dann Phase 2 (Training) parallel laufen lassen, während Phase 3 vorbereitet wird.

---

**Branch**: `feature/rl-comparison`  
**Status**: ⏳ Ready for Implementation  
**Last Updated**: November 8, 2025
