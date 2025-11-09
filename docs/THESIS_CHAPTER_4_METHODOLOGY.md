# Kapitel 4 – Methodik und Modellaufbau

## Zusammenfassung für Thesis

Dieses Dokument fasst die Methodik und den Modellaufbau des implementierten Engstellen-Dispatching-Systems zusammen. Es dient als Grundlage für Kapitel 4 der Bachelorarbeit und beschreibt:

1. **Architektur und Design** – Modularer Aufbau, Designmuster, Schnittstellen
2. **Simulationsumgebung** – Discrete-Time-Simulation, Zustandsmodell, Szenario-Konfiguration
3. **Dispatching-Strategien** – Greedy-Heuristiken, MIP-Optimierung, Reinforcement Learning
4. **Evaluationsdesign** – KPIs, Multi-Seed-Protokoll, Reproduzierbarkeit

---

## 4.1 Architektur und Design

### 4.1.1 Modulare Systemarchitektur

Das System folgt einer **layered architecture** mit klarer Trennung der Verantwortlichkeiten:

```
┌─────────────────────────────────────────────────────────┐
│              Evaluation & Benchmarking                  │
│  (benchmark_orchestrator.py, kpi.py)                    │
└─────────────────────────────────────────────────────────┘
                         ▲
                         │
┌─────────────────────────────────────────────────────────┐
│              Dispatchers (Decision Layer)               │
│  - greedy.py (FCFS, EDD)                                │
│  - mip_dispatcher.py (OR-Tools)                         │
│  - adaptive_dispatcher.py (Hybrid)                      │
│  - RL Agents (PPO via Stable-Baselines3)                │
└─────────────────────────────────────────────────────────┘
                         ▲
                         │
┌─────────────────────────────────────────────────────────┐
│           Simulation Environment (Core)                 │
│  - core_env.py (BottleneckEnv)                          │
│  - env_wrapper.py (Gymnasium compatibility)             │
│  - scenario.py (Dataclasses: Train, Bottleneck, Link)  │
└─────────────────────────────────────────────────────────┘
                         ▲
                         │
┌─────────────────────────────────────────────────────────┐
│             Configuration Management                    │
│  - scenario_loader.py (YAML parsing)                    │
│  - rl_config.py (RL hyperparameters)                    │
│  - scenario_a.yml ... scenario_l.yml                    │
└─────────────────────────────────────────────────────────┘
```

**Design-Prinzipien:**

1. **Separation of Concerns:**
   - Environment: Simuliert Zustandstransitionen, kennt keine Dispatching-Logik
   - Dispatchers: Treffen Entscheidungen, kennen keine Simulationsdetails
   - Evaluation: Berechnet KPIs, ist agnostisch gegenüber Strategien

2. **Dependency Inversion:**
   - Alle Dispatcher implementieren implizites Interface: `dispatch()` → `Optional[int]`
   - Environment bietet minimale Public API: `reset()`, `step(action)`, `get_completion_stats()`
   - Orchestrator arbeitet mit allen Dispatchers über uniforme Schnittstelle

3. **Open/Closed Principle:**
   - Neue Dispatchers können ohne Änderung des Environments hinzugefügt werden
   - Neue Szenarien können via YAML-Konfiguration hinzugefügt werden
   - Neue KPIs können in `kpi.py` hinzugefügt werden, ohne Dispatchers zu ändern

### 4.1.2 Zentrale Schnittstellen

**Environment → Dispatcher:**

```python
class BottleneckEnv:
    def reset() -> Dict[str, Any]:
        """Initialisiert Szenario, liefert initiale Observation."""
    
    def step(train_id: Optional[int]) -> Tuple[Dict, float, bool, Dict]:
        """Führt eine Zeitschrittaktion aus:
        - train_id: Zug-ID zum Dispatchen (None = no-op)
        - Returns: (observation, reward, done, info)
        """
    
    def get_completion_stats() -> Dict[str, float]:
        """Gibt KPIs zurück: avg_delay, max_delay, p95_delay, 
        completion_rate, throughput."""
```

**Dispatcher → Environment (Pull-basiert):**

```python
class GreedyDispatcher:
    def __init__(env: BottleneckEnv, strategy: str):
        """Kapselt Environment, wählt Strategie (fcfs/edd)."""
    
    def dispatch() -> Optional[int]:
        """Entscheidet welcher Zug dispatched wird.
        - Returns: train_id oder None
        """
    
    def run_episode() -> Dict[str, float]:
        """Führt vollständige Episode aus (loop: dispatch → step).
        - Returns: Completion-Statistiken
        """
```

**Orchestrator → Alle Komponenten:**

```python
class BenchmarkOrchestrator:
    def benchmark_classical_dispatchers(
        dispatcher_configs: Dict[str, callable]
    ) -> List[BenchmarkResult]:
        """Evaluiert klassische Dispatcher über alle Szenarien."""
    
    def benchmark_rl_agents(
        rl_agents: Dict[str, tuple]
    ) -> List[BenchmarkResult]:
        """Evaluiert RL-Agenten über kompatible Szenarien."""
    
    def generate_summary_report() -> Dict[str, dict]:
        """Aggregiert Statistiken pro Dispatcher."""
```

### 4.1.3 Designmuster

**1. Factory Pattern (Scenario Creation):**

```python
class YAMLScenarioLoader:
    def load_scenario(name: str, seed: int) -> Scenario:
        """Erzeugt Scenario-Objekt aus YAML-Konfiguration.
        - Parst Ankunftsverteilung (uniform, poisson)
        - Parst Deadline-Verteilung (uniform, bimodal, priority_groups)
        - Generiert deterministisch Züge mit gegebenem Seed
        """
```

**Vorteil:** Neue Szenarien können deklarativ definiert werden ohne Code-Änderungen.

**2. Strategy Pattern (Dispatchers):**

```python
class GreedyDispatcher:
    def __init__(env, strategy: str):  # strategy ∈ {"fcfs", "edd"}
        self.strategy = strategy
    
    def dispatch():
        if self.strategy == "fcfs":
            return min(waiting, key=lambda t: t.release_time)
        elif self.strategy == "edd":
            return min(waiting, key=lambda t: t.scheduled_slot)
```

**Vorteil:** Gleicher Dispatcher-Code, unterschiedliche Sortierkriterien.

**3. Adapter Pattern (Gymnasium Wrapper):**

```python
class BottleneckEnvGym(gym.Env):
    """Adaptiert BottleneckEnv auf Gymnasium-Interface.
    - Konvertiert dict observation → numpy array
    - Mappt train_id → discrete action space [0, n]
    - Fügt reward shaping hinzu für RL
    """
```

**Vorteil:** RL-Algorithmen (PPO, DQN) können standardisiertes Gymnasium-Interface nutzen.

**4. Template Method Pattern (Episode Execution):**

```python
class BaseDispatcher:
    def run_episode():
        """Template für alle Dispatchers:
        1. env.reset()
        2. while not done:
             a. dispatch() → train_id
             b. env.step(train_id)
        3. return env.get_completion_stats()
        """
```

**Vorteil:** Uniforme Evaluationslogik, keine Code-Duplikation.

---

## 4.2 Simulationsumgebung

### 4.2.1 Discrete-Time Simulation Model

**Zeitmodell:**

- **Zeitdiskretisierung:** Ganzzahlige Zeitschritte `t ∈ ℕ₀`, `dt = 1` (Minute)
- **Zeithorizont:** `T_max` (szenario-abhängig, typisch 50–150 Schritte)
- **Deterministische Transitions:** Kein stochastisches Rauschen, bei gleichem Seed identische Abläufe

**Zustandsraum:**

Der Simulationszustand zum Zeitpunkt `t` besteht aus:

1. **Train States:** Für jeden Zug `i`:
   ```
   Train_i = {
       id: int,
       release_time: int,           # Ankunft an Engstelle
       scheduled_slot: int,          # Geplanter Zeitpunkt
       status: {NOT_ARRIVED, WAITING, IN_BOTTLENECK, DONE},
       entry_time: int,              # -1 wenn noch nicht eingetreten
       exit_time: int                # -1 wenn noch nicht fertig
   }
   ```

2. **Bottleneck States:** Für jeden Bottleneck `b`:
   ```
   Bottleneck_b = {
       id: int,
       capacity: int,                # Typisch 1 (exklusive Ressource)
       travel_time: int,             # Traversierungszeit (2–4 Schritte)
       safety_margin: int,           # Min. Abstand zwischen Zügen (1 Schritt)
       occupied_until: int           # Zeitpunkt bis Bottleneck blockiert
   }
   ```

3. **Link States:** Für jeden Link `l` (Verbindung zwischen Bottlenecks):
   ```
   Link_l = {
       from_bottleneck: int,         # -1 für Start
       to_bottleneck: int,
       travel_time: int,             # Reisezeit auf Link
       trains_on_link: List[int]     # Züge aktuell auf Link
   }
   ```

4. **Global State:**
   ```
   Global = {
       current_time: int,            # t
       completed_trains: List[int],  # IDs fertiggestellter Züge
       waiting_trains: List[int]     # IDs wartender Züge
   }
   ```

**Zustandstransition (Step-Funktion):**

```
Algorithmus: BottleneckEnv.step(train_id)
─────────────────────────────────────────────────────
Eingabe: train_id ∈ {0, ..., n-1} ∪ {None}
Ausgabe: (observation, reward, done, info)

1. t ← t + 1  // Zeitschritt inkrementieren

2. // Phase 1: Update Arrivals
   FOR EACH train ∈ trains DO
       IF train.release_time == t AND train.status == NOT_ARRIVED THEN
           train.status ← WAITING

3. // Phase 2: Update Bottleneck Traversals
   FOR EACH bottleneck ∈ bottlenecks DO
       IF train_in_bottleneck[bottleneck.id] ≠ None THEN
           train ← trains[train_in_bottleneck[bottleneck.id]]
           IF t >= bottleneck.occupied_until[bottleneck.id] THEN
               // Zug hat Bottleneck verlassen
               train.status ← DONE
               train.exit_time ← t
               train_in_bottleneck[bottleneck.id] ← None

4. // Phase 3: Dispatcher Action
   IF train_id ≠ None THEN
       train ← trains[train_id]
       IF train.status == WAITING AND bottleneck_free(0) THEN
           // Dispatch train
           train.status ← IN_BOTTLENECK
           train.entry_time ← t
           first_bn ← bottlenecks[0]
           bottleneck.occupied_until[0] ← t + first_bn.travel_time
           train_in_bottleneck[0] ← train_id
       ELSE
           // Illegal action: train nicht wartend oder Bottleneck besetzt
           RAISE ValueError

5. // Phase 4: Compute Observation & Reward
   observation ← _get_obs()
   reward ← -sum(delay for completed trains)  // Minimiere Verzögerung
   done ← (all trains completed) OR (t >= T_max)
   
   RETURN (observation, reward, done, info)
```

**Beobachtungsraum (Observation):**

Das Environment liefert einen Observation-Dictionary für Dispatcher:

```python
observation = {
    "time": int,                                    # Aktueller Zeitschritt
    "waiting_trains": List[int],                    # IDs wartender Züge
    "bottleneck_free": bool,                        # True wenn Bottleneck 0 frei
    "train_info": {
        train_id: {
            "release_time": int,
            "scheduled_slot": int,
            "current_delay": int,                   # max(0, t - scheduled_slot)
            "status": str
        }, ...
    }
}
```

Für RL-Agenten wird dies in einen **fixen numerischen Vektor** konvertiert:

```
obs_array = [
    // Für jeden Zug i (total n Züge):
    is_waiting_i,           // 1 wenn WAITING, sonst 0
    current_delay_i,        // normalisiert durch T_max
    release_time_i,         // normalisiert [0,1]
    scheduled_slot_i,       // normalisiert [0,1]
    
    // Global:
    bottleneck_free         // 1 wenn frei, sonst 0
]
```

→ **Dimensionalität:** `4n + 1` (z.B. 61 Features bei 15 Zügen)

**Limitation:** Fixe Beobachtungsgröße limitiert RL auf Szenarien mit gleicher Zuganzahl (`n=15` → Szenarien A, B, H).

### 4.2.2 Szenario-Konfigurationssystem

**YAML-basierte Deklaration:**

Szenarien werden in `engstellensim/config/scenarios/*.yml` definiert. Beispiel (`scenario_a.yml`):

```yaml
scenario:
  name: "A"
  description: "Baseline - Uniform Arrivals & Uniform Deadlines"
  num_trains: 15

arrivals:
  type: "uniform"
  parameters:
    min_gap: 1        # Min. Zeitlücke zwischen Ankünften
    max_gap: 3        # Max. Zeitlücke

deadlines:
  type: "uniform"
  parameters:
    offset: 15        # Deadline = release_time + offset

bottleneck:
  capacity: 1
  travel_time: 2
  safety_margin: 1

time_horizon_buffer: 50  # Extra Puffer nach letztem Deadline
```

**Unterstützte Ankunftsverteilungen:**

1. **Uniform:** 
   - Züge treffen mit gleichmäßigen Abständen ein
   - `release_time_i = release_time_{i-1} + random.randint(min_gap, max_gap)`

2. **Poisson:**
   - Realistische Ankunftsprozesse (Exponentialverteilung)
   - `inter_arrival ~ Exp(λ)` → `release_time_i = release_time_{i-1} + ⌈-ln(U) / λ⌉`

**Unterstützte Deadline-Verteilungen:**

1. **Uniform:** Alle Züge haben gleichen Puffer (`scheduled_slot = release_time + offset`)

2. **Bimodal:** Mischung aus engen und lockeren Deadlines
   ```yaml
   type: "bimodal"
   parameters:
     high_prob: 0.5        # 50% enge Deadlines
     high_offset: 1        # Enge: release_time + 1
     low_offset: 15        # Lockere: release_time + 15
   ```

3. **Priority Groups:** Simuliert Express- vs. Güterzüge
   ```yaml
   type: "priority_groups"
   parameters:
     high_priority_ratio: 0.6   # 60% Hochpriorität
     high_deadline: 2            # Enge Deadline
     low_deadline: 30            # Lockere Deadline
   ```

**Loader-Implementierung (Pseudocode):**

```
Funktion: YAMLScenarioLoader.load_scenario(name, seed)
──────────────────────────────────────────────────────
1. yaml_config ← parse_yaml(f"scenario_{name}.yml")
2. random.seed(seed)  // Deterministisch

3. // Generiere Ankünfte
   arrivals ← generate_arrivals(yaml_config.arrivals)
   
4. // Generiere Deadlines
   deadlines ← generate_deadlines(yaml_config.deadlines, arrivals)

5. // Erstelle Züge
   trains ← []
   FOR i ← 0 TO num_trains-1 DO
       trains.append(Train(
           id=i, 
           release_time=arrivals[i],
           scheduled_slot=deadlines[i]
       ))

6. // Erstelle Bottleneck(s)
   bottleneck ← Bottleneck(
       id=0,
       capacity=yaml_config.bottleneck.capacity,
       travel_time=yaml_config.bottleneck.travel_time
   )

7. RETURN Scenario(trains, [bottleneck], time_horizon)
```

### 4.2.3 Szenario-Portfolio

Das System umfasst **12 Szenarien (A–L)** zur Evaluierung unterschiedlicher Merkmale:

| Szenario | Züge | Ankunft | Deadline | Charakteristik |
|----------|------|---------|----------|----------------|
| **A** | 15 | Uniform | Uniform | Baseline (einfach) |
| **B** | 15 | Uniform | Bimodal | Mischung eng/locker |
| **C** | 20 | Poisson | Uniform | Realistische Ankünfte |
| **D** | 20 | Poisson | Bimodal | Komplex: Poisson + Bimodal |
| **E** | 30 | Poisson (λ=3) | Bimodal | Peak Hour (Hochlast) |
| **F** | 25 | Poisson (λ=2) | Priority Groups | Express vs. Güter |
| **G** | 20 | Burst (3 Wellen) | Bimodal | Wellenförmiger Verkehr |
| **H** | 15 | Uniform | Bimodal | Variable BN-Geschwindigkeit |
| **I** | 18 | Uniform | Tight Only | Alle Deadlines eng |
| **J** | 22 | Poisson | Loose Only | Alle Deadlines locker |
| **K** | 28 | Poisson (λ=2.5) | Bimodal | Mittelschwer |
| **L** | 32 | Poisson (λ=1) | Uniform | Spärlicher Verkehr |

**Szenario-Auswahl für RL:** Nur A, B, H (alle 15 Züge) → Fixed Observation Space

**Szenario-Auswahl für Klassisch:** Alle 12 → Demonstriert Skalierbarkeit

---

## 4.3 Dispatching-Strategien

### 4.3.1 Greedy-Heuristiken (FCFS, EDD)

**Implementierung:**

```python
class GreedyDispatcher:
    def __init__(self, env: BottleneckEnv, strategy: str):
        self.env = env
        self.strategy = strategy  # "fcfs" oder "edd"
    
    def dispatch(self) -> Optional[int]:
        """Entscheidet welcher Zug dispatched wird."""
        # Hole wartende Züge
        waiting = [t for t in self.env.trains 
                   if t.status == TrainStatus.WAITING]
        
        if not waiting:
            return None
        
        # Prüfe ob Bottleneck frei
        if not self._bottleneck_free():
            return None
        
        # Wähle Zug nach Strategie
        if self.strategy == "fcfs":
            selected = min(waiting, key=lambda t: (t.release_time, t.id))
        elif self.strategy == "edd":
            selected = min(waiting, key=lambda t: (t.scheduled_slot, t.id))
        else:
            raise ValueError(f"Unknown strategy: {self.strategy}")
        
        return selected.id
```

**Algorithmen (Pseudocode):**

**FCFS (First-Come, First-Served):**

```
Eingabe: Menge wartender Züge W = {t₁, ..., tₖ}
Ausgabe: Zug-ID i* zum Dispatchen

i* ← argmin_{i ∈ W} (release_time_i, id_i)
RETURN i*
```

- **Zeitkomplexität:** O(n log n) (Sortierung)
- **Fairness:** Maximal (strikt sequenziell)
- **Optimalität:** Keine Garantie für min. Verzögerung

**EDD (Earliest Due Date):**

```
Eingabe: Menge wartender Züge W = {t₁, ..., tₖ}
Ausgabe: Zug-ID i* zum Dispatchen

i* ← argmin_{i ∈ W} (scheduled_slot_i, id_i)
RETURN i*
```

- **Zeitkomplexität:** O(n log n)
- **Fairness:** Keine (priorisiert dringende Züge)
- **Optimalität:** **Optimal für 1|r_i|∑T_i** (Jackson's Rule, 1955)

**Theoretische Grundlage:** Siehe Kapitel 2.2 (Jackson's Rule für non-preemptive scheduling).

### 4.3.2 MIP-basierte Optimierung mit Receding Horizon

**Konzept:**

Anstatt global über alle Züge zu optimieren (NP-hard), nutzen wir **Receding Horizon Control**:

1. Betrachte nur die nächsten `k` wartenden Züge (Lookahead Window)
2. Löse MIP für diese `k` Züge
3. Dispatche nur den ersten Zug aus der Lösung
4. Schiebe Fenster weiter (receding horizon)

**MIP-Formulierung (für Lookahead-Fenster):**

Gegeben: Menge wartender Züge `W = {1, ..., k}`, Zeitpunkt `t`

**Entscheidungsvariablen:**
```
x_i ∈ {0, 1}   für i ∈ W    // 1 wenn Zug i dispatched wird
s_i ≥ 0        für i ∈ W    // Startzeitpunkt von Zug i an Engstelle
```

**Zielfunktion:**
```
minimize  ∑_{i ∈ W} max(0, s_i + τ_bn - d_i)

wobei:
    τ_bn = bottleneck.travel_time (Traversierungszeit)
    d_i = scheduled_slot_i (Deadline)
```

**Constraints:**

1. **Release Constraints:** Zug kann nicht vor Ankunft dispatched werden
   ```
   s_i ≥ r_i    ∀i ∈ W
   ```

2. **Sequencing Constraints:** Nur ein Zug gleichzeitig im Bottleneck
   ```
   s_j ≥ s_i + τ_bn + σ    ODER    s_i ≥ s_j + τ_bn + σ
   
   wobei σ = safety_margin (1 Zeitschritt)
   ```
   
   **Implementierung mit Big-M:**
   ```
   s_j ≥ s_i + τ_bn + σ - M(1 - y_ij)
   s_i ≥ s_j + τ_bn + σ - M·y_ij
   y_ij ∈ {0, 1}
   
   wobei M = T_max (hinreichend groß)
   ```

3. **Capacity Constraints:** Bottleneck-Kapazität = 1
   ```
   ∑_{i: s_i ≤ t < s_i + τ_bn} x_i ≤ 1    ∀t
   ```

**Solver:** OR-Tools (pywraplp), Fallback auf HiGHS

**Implementierung (Pseudocode):**

```
Klasse: MIPDispatcher
──────────────────────────────────────────────────────

Attribute:
    horizon_k: int = 5           // Lookahead-Fenster

Methode: dispatch()
──────────────────────────────────────────────────────
1. waiting ← get_waiting_trains()
   IF |waiting| == 0 THEN RETURN None

2. // Wähle nächste k Züge (nach EDD sortiert als Heuristik)
   lookahead ← sort(waiting, key=scheduled_slot)[0:horizon_k]

3. // Formuliere MIP
   model ← create_mip_model()
   x, s ← add_decision_variables(lookahead)
   add_constraints(lookahead, s)
   set_objective(lookahead, s)

4. // Löse MIP
   status ← solver.Solve(model)
   
   IF status == OPTIMAL THEN
       // Nutze MIP-Lösung
       selected ← argmin_{i ∈ lookahead} s_i
       RETURN selected.id
   ELSE
       // Fallback auf Greedy EDD
       RETURN greedy_edd_dispatcher.dispatch()
```

**Vorteile:**
- Lookahead ermöglicht bessere Decisions als Greedy
- Polynomial in `k` (praktisch lösbar für k=5)
- Theoretisch optimal für betrachtetes Fenster

**Nachteile:**
- Keine globale Optimalität (Horizon-Effekt)
- Rechenzeit höher als Greedy (ca. 10–50ms pro Dispatch)

### 4.3.3 Reinforcement Learning Dispatchers

**RL-Formulierung als Markov Decision Process (MDP):**

**State Space `S`:**
```
s_t = (
    waiting_trains_t,           // IDs wartender Züge
    bottleneck_free_t,          // Boolean: Engstelle frei?
    train_features_t            // Für jeden Zug: [delay, release, deadline, status]
)
```

→ Numerische Repräsentation: `obs ∈ ℝ^(4n+1)` (siehe 4.2.1)

**Action Space `A`:**
```
a_t ∈ {0, 1, ..., n-1, n}

wobei:
    a_t = i  →  Dispatche Zug i
    a_t = n  →  No-op (warte)
```

**Reward Function `R`:**
```
r_t = -∑_{i ∈ completed_at_t} delay_i - 0.01

wobei:
    delay_i = max(0, exit_time_i - scheduled_slot_i)
```

→ Ziel: Minimiere kumulative Verzögerung, bevorzuge schnelle Abwicklung

**Transition Function `P`:**

Deterministisch durch `BottleneckEnv.step()` (siehe 4.2.1)

**Discount Factor `γ`:**
```
γ = 0.99
```

**Policy `π`:**

```
π: S → Δ(A)    // Abbildung von Zustand auf Wahrscheinlichkeitsverteilung über Aktionen
```

**Algorithmus: Proximal Policy Optimization (PPO)**

PPO (Schulman et al., 2017) optimiert die Policy mit **clipped surrogate objective**:

```
L^CLIP(θ) = 𝔼_t [ min(
    r_t(θ) Â_t,
    clip(r_t(θ), 1-ε, 1+ε) Â_t
)]

wobei:
    r_t(θ) = π_θ(a_t | s_t) / π_θ_old(a_t | s_t)   // Probability ratio
    Â_t = GAE(γ, λ)                                  // Generalized Advantage Estimate
    ε = 0.2                                          // Clip range
```

**Hyperparameter-Konfiguration:**

Das System unterstützt **4 RL-Strategien** mit unterschiedlichen Hyperparametern:

| Strategie | Learning Rate | Entropy Coeff. | N-Steps | Charakteristik |
|-----------|---------------|----------------|---------|----------------|
| **Baseline** | 3e-4 | 0.0 | 512 | Standard PPO |
| **Conservative** | 3e-4 | 0.01 | 2048 | Mehr Exploration |
| **Aggressive** | 1e-3 | 0.0 | 256 | Schnelle Konvergenz |
| **Curriculum** | 3e-4 → 1.5e-4 | 0.01 → 0.005 | 512 | Progressive Training |

**Conservative Strategy:** Fokus auf Exploration
```yaml
learning_rate: 3e-4
entropy_coefficient: 0.01     # Hohe Exploration
n_steps: 2048                 # Mehr Samples pro Update
gamma: 0.99
gae_lambda: 0.95
```

**Aggressive Strategy:** Fokus auf schnelle Konvergenz
```yaml
learning_rate: 1e-3           # Höher
entropy_coefficient: 0.0      # Keine Exploration-Bonus
n_steps: 256                  # Häufigere Updates
gamma: 0.99
clip_range: 0.1               # Kleinerer Clip (vorsichtigere Updates)
```

**Curriculum Learning:**

```
Phase 1 (Easy):   Szenarien A, B (33.3k steps)
    lr = 3e-4, entropy = 0.01

Phase 2 (Medium): Szenario H (33.3k steps)
    lr = 2e-4, entropy = 0.005

Phase 3 (Hard):   Mix A, B, H (33.3k steps)
    lr = 1.5e-4, entropy = 0.005
```

**Vorteil:** Inkrementeller Schwierigkeitsaufbau vermeidet frühes Steckenbleiben

**Training-Prozedur (Pseudocode):**

```
Klasse: RLTrainer
──────────────────────────────────────────────────────

Attribute:
    config: RLConfig            // Hyperparameter
    env: BottleneckEnvGym       // Gymnasium-Wrapper
    model: PPO                  // Stable-Baselines3

Methode: train()
──────────────────────────────────────────────────────
1. // Initialisiere PPO
   self.model ← PPO(
       policy="MlpPolicy",      // Multilayer Perceptron
       env=self.env,
       learning_rate=config.learning_rate,
       n_steps=config.n_steps,
       batch_size=config.batch_size,
       gamma=config.gamma,
       ent_coef=config.entropy_coefficient
   )

2. // Training Loop
   FOR step ← 0 TO config.total_steps DO
       // Sammle Trajektorien (n_steps)
       rollout ← collect_rollouts(env, model.policy, n_steps)
       
       // Berechne GAE
       advantages ← compute_gae(rollout, γ, λ)
       
       // Update Policy (n_epochs Mini-Batch SGD)
       FOR epoch ← 1 TO config.n_epochs DO
           FOR batch ← mini_batches(rollout, batch_size) DO
               loss ← compute_ppo_loss(batch, advantages)
               optimizer.step(loss)
       
       // Logging
       IF step % log_interval == 0 THEN
           log_metrics(step, loss, mean_reward)

3. // Speichere Modell
   model.save(config.model_path)
   RETURN model
```

**Evaluation-Protokoll:**

Für RL-Agenten:
- **Multi-Seed Training:** Jede Strategie trainiert auf 5 Seeds (42, 123, 456, 789, 999)
- **Evaluation:** Jede trainierte Agent evaluiert auf denselben 5 Seeds
- **Aggregation:** Mittelwert und Standardabweichung über alle Seeds

---

## 4.4 Evaluationsdesign

### 4.4.1 Key Performance Indicators (KPIs)

**Definition der Metriken:**

1. **Durchschnittliche Verzögerung (Average Delay):**
   ```
   D_avg = (1/n) ∑_{i=1}^n max(0, exit_time_i - scheduled_slot_i)
   ```
   
   - **Bedeutung:** Mittlere Verspätung aller Züge
   - **Einheit:** Zeitschritte (Minuten)
   - **Optimal:** 0 (alle Züge pünktlich)

2. **Maximale Verzögerung (Max Delay):**
   ```
   D_max = max_{i=1}^n (exit_time_i - scheduled_slot_i)
   ```
   
   - **Bedeutung:** Worst-Case Verspätung
   - **Relevant für:** Garantien, SLA-Compliance

3. **95. Perzentil Verzögerung (P95 Delay):**
   ```
   D_p95 = Quantile_{0.95}(delay_1, ..., delay_n)
   ```
   
   - **Bedeutung:** 95% der Züge haben ≤ D_p95 Verspätung
   - **Robustheit:** Unempfindlich gegenüber Outliers

4. **Completion Rate:**
   ```
   CR = (# completed trains) / (# total trains)
   ```
   
   - **Bedeutung:** Anteil fertiggestellter Züge
   - **Ideal:** 1.0 (alle Züge fertig)

5. **Throughput:**
   ```
   TP = (# completed trains) / T_total
   ```
   
   - **Bedeutung:** Züge pro Zeiteinheit
   - **Einheit:** Züge/Minute

**Berechnung (Pseudocode):**

```
Funktion: compute_kpis(trains: List[Train]) → Dict[str, float]
───────────────────────────────────────────────────────────────
1. completed ← [t for t in trains if t.status == DONE]
2. total ← len(trains)

3. IF len(completed) == 0 THEN
       RETURN {avg_delay: ∞, max_delay: ∞, ...}

4. delays ← [max(0, t.exit_time - t.scheduled_slot) for t in completed]

5. RETURN {
       "avg_delay": mean(delays),
       "max_delay": max(delays),
       "p95_delay": percentile(delays, 95),
       "completion_rate": len(completed) / total,
       "throughput": len(completed) / max(t.exit_time for t in completed)
   }
```

### 4.4.2 Benchmark-Orchestrierung

**Unified Evaluation Framework:**

```python
class BenchmarkOrchestrator:
    """Zentrale Evaluations-Schnittstelle für alle Dispatcher."""
    
    def __init__(self, scenarios_dir: Path):
        self.loader = YAMLScenarioLoader(scenarios_dir)
        self.results = []
    
    def benchmark_classical_dispatchers(
        dispatcher_configs: Dict[str, callable],
        seed: int = 42
    ) -> List[BenchmarkResult]:
        """Evaluiert FCFS, EDD, Constraint, Adaptive über alle Szenarien."""
    
    def benchmark_rl_agents(
        rl_agents: Dict[str, tuple],
        seeds: List[int] = [42, 123, 456, 789, 999]
    ) -> List[BenchmarkResult]:
        """Evaluiert RL-Agenten über kompatible Szenarien (A, B, H)."""
    
    def generate_summary_report() -> Dict[str, dict]:
        """Aggregiert Statistiken: Mittelwert, Stddev, Min, Max."""
```

**Evaluation-Prozedur:**

```
Algorithmus: Unified Benchmark
──────────────────────────────────────────────────────
1. FOR EACH scenario ∈ {A, B, ..., L} DO
       FOR EACH dispatcher ∈ {FCFS, EDD, MIP, Adaptive} DO
           env ← BottleneckEnv(load_scenario(scenario, seed=42))
           stats ← dispatcher.run_episode(env)
           results.append(BenchmarkResult(
               scenario=scenario,
               dispatcher=dispatcher.name,
               completion_rate=stats.completion_rate,
               avg_delay=stats.avg_delay,
               ...
           ))

2. FOR EACH scenario ∈ {A, B, H} DO  // Nur RL-kompatibel
       FOR EACH rl_agent ∈ {Baseline, Conservative, Aggressive, Curriculum} DO
           FOR EACH seed ∈ {42, 123, 456, 789, 999} DO
               env ← BottleneckEnvGym(load_scenario(scenario, seed))
               stats ← run_rl_episode(rl_agent, env)
               results.append(BenchmarkResult(...))

3. // Aggregation
   summary ← {}
   FOR EACH dispatcher DO
       summary[dispatcher] ← {
           mean_avg_delay: mean([r.avg_delay for r in results if r.dispatcher == dispatcher]),
           std_avg_delay: std([...]),
           success_rate: sum([r.completion_rate == 1.0 for r in results]) / total
       }

4. RETURN summary
```

### 4.4.3 Reproduzierbarkeit

**Determinismus-Garantien:**

1. **Seed-basierte Randomisierung:**
   ```python
   random.seed(seed)
   np.random.seed(seed)
   torch.manual_seed(seed)
   ```

2. **Deterministische Environments:**
   - Keine stochastischen Transitions
   - Gleicher Seed → identische Zugankünfte, Deadlines
   - Gleiche Action-Sequenz → identisches Ergebnis

3. **RL-Training:**
   - Stabile-Baselines3 mit `seed` Parameter
   - Deterministische Policy Evaluation (`deterministic=True`)

4. **Versionierung:**
   - Git-basierte Code-Versionierung
   - Gespeicherte Modelle mit Hyperparameter-Logs
   - Scenario-YAML fixiert in Repository

**Multi-Seed Evaluation (RL):**

- **Zweck:** Erfassung der Varianz durch RL-Trainingsdynamik
- **Seeds:** 42, 123, 456, 789, 999 (5 unabhängige Trainingsläufe)
- **Aggregation:** Mittelwert ± Standardabweichung
- **Beispiel:**
  ```
  Conservative Strategy on Scenario A:
      Avg Delay: 0.79 ± 0.12 (mean over 5 seeds)
      Completion: 86.7%
  ```

**Logging und Traceability:**

```python
@dataclass
class BenchmarkResult:
    scenario_name: str
    dispatcher_name: str
    strategy_type: str          # "greedy" | "optimization" | "rl"
    seed: int
    success: bool
    avg_delay: float
    max_delay: float
    p95_delay: float
    completion_rate: float
    timestamp: str              # ISO 8601
```

→ Alle Ergebnisse gespeichert in `results/benchmarks/*.json` + CSV

### 4.4.4 Fairness der Vergleichbarkeit

**Gleiche Ausgangsbedingungen:**

1. **Identische Szenarien:** Alle Dispatcher evaluieren auf denselben YAML-Konfigurationen
2. **Identische Seeds:** Klassische Dispatcher nutzen Seed 42
3. **Identische Observation:** Alle Dispatcher erhalten gleiche Umgebungsinformation
4. **Keine Cheating:** RL-Agenten haben keinen Zugriff auf zukünftige Ankünfte

**Action Space Consistency:**

- Alle Dispatcher treffen Decisions im gleichen Zeitschritt
- No-op (kein Dispatch) ist für alle erlaubt
- Keine pre-scheduling: Decisions nur wenn Bottleneck frei

**Computational Resources:**

- MIP: OR-Tools mit Timeout 5s (Fallback auf Greedy)
- RL: Inference auf CPU (kein GPU-Vorteil)
- Greedy: O(n log n), vernachlässigbar

**Limitation Transparency:**

- RL nur auf 15-Zug-Szenarien (A, B, H) → klar dokumentiert
- MIP Receding Horizon (k=5) → keine globale Optimalität
- Adaptive Dispatcher: Threshold-Parameter (5) → fixed

---

## 4.5 Zusammenfassung und Ausblick

### 4.5.1 Architektur-Vorteile

**Modularität:**
- Neue Dispatcher ohne Environment-Änderungen integrierbar
- Neue Szenarien via YAML hinzufügbar
- Neue KPIs in `kpi.py` ohne Dispatcher-Änderungen

**Erweiterbarkeit:**
- Multi-Bottleneck: Infrastructure vorhanden (Links, Bottleneck-IDs)
- Alternative RL-Algorithmen: Gymnasium-Wrapper kompatibel
- Online-Learning: RL-Agents können während Simulation aktualisiert werden

**Reproduzierbarkeit:**
- Deterministisch bei gesetztem Seed
- Versionierte Konfigurationen (Git)
- Vollständiges Logging (BenchmarkResult)

### 4.5.2 Limitation und Trade-offs

**RL Fixed Observation Space:**
- **Problem:** `obs ∈ ℝ^(4n+1)` → nur Szenarien mit `n=15` Zügen
- **Lösung (Future Work):** Graph Neural Networks (variable Anzahl Nodes)

**MIP Receding Horizon:**
- **Problem:** Keine globale Optimalität (Horizon-Effekt)
- **Trade-off:** Rechenzeit vs. Optimalitätsgap akzeptabel (k=5 ausreichend)

**Single Bottleneck Focus:**
- **Aktuell:** System unterstützt Multi-Bottleneck, aber Evaluation fokussiert Single
- **Grund:** Komplexität der RL-Zustandsraum-Repräsentation
- **Future Work:** Hierarchical RL für Multi-Stage-Netzwerke

### 4.5.3 Methodische Beiträge

1. **Unified Evaluation Framework:**
   - Erstmals direkter Vergleich: Greedy, MIP, RL auf identischen Szenarien
   - Fair Comparison durch gleiche Observation und Action Spaces

2. **Realistic Scenario Portfolio:**
   - 12 Szenarien decken verschiedene Traffic-Patterns ab
   - YAML-Konfiguration ermöglicht systematische Parametervariationen

3. **RL-Strategy Variants:**
   - 4 Strategien (Baseline, Conservative, Aggressive, Curriculum)
   - Demonstriert Sensitivität gegenüber Hyperparametern

4. **Reproducibility First:**
   - Deterministisch, versioniert, logged
   - Multi-Seed Evaluation erfasst RL-Varianz

---

## Appendix: Wichtige Dateien und Zeilen

**Core Environment:**
- `engstellensim/env/core_env.py` (Zeilen 1–307): `BottleneckEnv.step()`, `_get_obs()`
- `engstellensim/env/scenario.py` (Zeilen 1–400): Dataclasses (Train, Bottleneck, Link)

**Dispatchers:**
- `engstellensim/dispatchers/greedy.py` (Zeilen 1–100): FCFS/EDD Implementation
- `engstellensim/dispatchers/mip_dispatcher.py` (Zeilen 1–150): MIP mit OR-Tools
- `engstellensim/dispatchers/adaptive_dispatcher.py` (Zeilen 1–120): Adaptive Strategy

**RL Infrastructure:**
- `engstellensim/rl/rl_trainer.py` (Zeilen 1–337): PPO Training Loop
- `engstellensim/rl/rl_config.py` (Zeilen 1–217): Hyperparameter Configs
- `engstellensim/env/env_wrapper.py` (Zeilen 1–180): Gymnasium Wrapper

**Configuration:**
- `engstellensim/config/scenario_loader.py` (Zeilen 1–150): YAML Parsing
- `engstellensim/config/scenarios/scenario_a.yml` (Beispiel)

**Evaluation:**
- `engstellensim/benchmark/benchmark_orchestrator.py` (Zeilen 1–368): Unified Evaluation
- `engstellensim/evaluation/kpi.py` (Zeilen 1–30): KPI Calculation

---

**Ende der Methodikzusammenfassung**

**Datum:** 9. November 2024  
**Version:** 1.0  
**Zweck:** Bachelorarbeit Kapitel 4 – Methodik und Modellaufbau
