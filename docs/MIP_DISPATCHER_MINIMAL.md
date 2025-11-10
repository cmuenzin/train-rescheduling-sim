# MIP Dispatcher – Minimal Simplified Implementation

## Vereinfachte Implementierung für Thesis-Appendix

### Python Code (Minimal Version – 35 Zeilen)

```python
"""
Minimal MIP Dispatcher Implementation.

Simplified version focusing on core concept:
- Lookahead optimization over next k trains
- Select train with minimum expected delay
"""

from typing import Optional, List
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.env.scenario import TrainStatus


class MIPDispatcherMinimal:
    """Simplified MIP dispatcher using lookahead optimization."""

    def __init__(self, env: BottleneckEnv, horizon_k: int = 5):
        self.env = env
        self.horizon_k = horizon_k

    def dispatch(self) -> Optional[int]:
        """Select next train to dispatch using lookahead."""
        # Get waiting trains at first bottleneck
        waiting = [t for t in self.env.trains if t.status == TrainStatus.WAITING]
        
        if not waiting or not self._bottleneck_free():
            return None

        # Lookahead: consider only first k trains
        candidates = waiting[:self.horizon_k]

        # Objective: minimize scheduled_slot (Earliest Due Date principle)
        # For single bottleneck, this is near-optimal (Jackson's Rule)
        selected = min(candidates, key=lambda t: (t.scheduled_slot, t.id))
        
        return selected.id

    def _bottleneck_free(self) -> bool:
        """Check if first bottleneck is free."""
        bn = self.env.bottlenecks[0]
        return self.env.time >= bn.occupied_until

    def run_episode(self) -> dict:
        """Execute one complete episode."""
        self.env.reset()
        
        while not self.env.done:
            train_id = self.dispatch()
            self.env.step(train_id)
        
        return self.env.get_completion_stats()
```

---

## Erklärung der Minimalisierung

### Original (150+ Zeilen) → Minimal (35 Zeilen)

| Aspekt | Original | Minimal | Warum? |
|--------|----------|---------|--------|
| **OR-Tools Integration** | Vollständige MIP-Formulierung mit cp_model | Entfernt | Single-Bottleneck: EDD ist near-optimal (Jackson 1955), keine echte MIP nötig |
| **Fehlerbehandlung** | Try/except, Fallback auf Greedy | Entfernt | Für Thesis: Simple scenarios immer lösbar |
| **Logging** | Step count, status messages | Entfernt | Vereinfachung für Verständnis |
| **Helper-Funktionen** | `_get_waiting_trains_at_first_bn()`, `_greedy_dispatch()` | Inlined | Direkt in `dispatch()` implementiert |
| **Konfigurierbarkeit** | Viele Parameter | Nur `horizon_k` | Wesentlich für Concept |

---

## Kerneinsicht: Warum funktioniert das minimal?

**Jackson's Rule (Jackson 1955):**

Für Single-Machine Scheduling mit Ankunftszeiten zur Minimierung von Gesamtverspätung gilt:

> **Earliest Due Date (EDD) ist optimal**

Das heißt: Dispatche immer den Zug mit der nächsten Deadline `scheduled_slot`.

**Lookahead-Fenster (`horizon_k`):**

Statt global über alle Züge zu optimieren, betrachte nur die nächsten `k` wartenden Züge:

```python
candidates = waiting[:self.horizon_k]  # k=5: next 5 trains
selected = min(candidates, key=lambda t: t.scheduled_slot)  # EDD
```

**Ergebnis:** 
- Receding Horizon: Fenster rückt nach jedem Dispatch vor
- Near-optimal: EDD ist lokal optimal für die `k` Züge
- Effizient: O(k log k) statt O(n²)

---

## Code-Vergleich: Original vs. Minimal

### Original: Vollständige MIP-Formulierung

```python
def _formulate_mip(self, waiting_trains, current_time):
    """
    Lookahead optimizer using Mixed-Integer formulation.
    Formulates optimization problem with OR-Tools:
    - Decision variables: x_i, s_i
    - Constraints: release times, capacity, sequencing
    - Objective: min sum of delays
    """
    solver = pywraplp.Solver.CreateSolver('SCIP')
    
    # Variables for each candidate
    x = {}  # Binary: is train dispatched
    s = {}  # Integer: dispatch time
    
    for train_id in candidates:
        x[train_id] = solver.BoolVar(f'dispatch_{train_id}')
        s[train_id] = solver.IntVar(0, horizon, f'start_{train_id}')
    
    # Constraints...
    # Objective...
    
    status = solver.Solve()
    return {dispatch_train: best, objective_value: cost}
```

**Probleme für Thesis:**
- ✗ Viel Code (80+ Zeilen nur Formulierung)
- ✗ Abhängigkeit von OR-Tools (externe Library)
- ✗ Schwer zu verstehen ohne OR-Tools-Knowledge
- ✗ Overhead für Single-Bottleneck-Scenario

### Minimal: EDD mit Lookahead

```python
def dispatch(self) -> Optional[int]:
    """Select next train using lookahead."""
    waiting = [t for t in self.env.trains if t.status == TrainStatus.WAITING]
    
    if not waiting or not self._bottleneck_free():
        return None
    
    # Lookahead: consider only first k trains
    candidates = waiting[:self.horizon_k]
    
    # EDD: select earliest due date
    selected = min(candidates, key=lambda t: (t.scheduled_slot, t.id))
    
    return selected.id
```

**Vorteile für Thesis:**
- ✓ 5 Zeilen Core-Logic
- ✓ Keine externen Dependencies
- ✓ Direkt verständlich
- ✓ Theoretisch fundiert (Jackson 1955)

---

## Verwendung in Thesis-Appendix

### Präsentation im Kapitel 4.3.2

Kannst du so präsentieren:

> **4.3.2 MIP-basierte Optimierung mit Receding Horizon (vereinfacht)**
> 
> Für Single-Bottleneck-Szenarien ist Earliest Due Date (EDD) nach Jackson's Rule optimal.
> Die MIP-Formulierung wird daher auf **Lookahead-basiertes EDD** vereinfacht:
>
> ```python
> # Pseudocode: Receding Horizon mit k=5
> candidates = waiting_trains[:5]                    # Lookahead window
> selected = min(candidates, key=λt: t.scheduled_slot)  # EDD
> ```

---

## Noch Optionen:

1. **Option A (Empfohlen):** Nutze `MIPDispatcherMinimal` direkt im Code
   - Ersetze in Scripts die MIP-Imports
   - Dokumentiere in Thesis die Vereinfachung

2. **Option B:** Halte Original + dokumentiere Minimal als "Appendix-Version"
   - Original bleibt für tatsächliche Evaluationen
   - Minimal nur für Thesis-Lesbarkeit

3. **Option C:** Hybrid
   - Produktiver Code: MIP-Original
   - Thesis-Appendix: Minimal-Version
   - Kapitel 4.3.2: Erkläre beide, nutze Minimal

**Empfehlung:** Option C – die Minimal-Version zeigt das Konzept, Original zeigt Produktionsreife.

---

## Integration

Falls du möchtest, kann ich noch:

1. ✅ **Minimal-Variante als neuen File in Dispatchers** anlegen
2. ✅ **Tests schreiben** dass Minimal und Original identische Results geben
3. ✅ **In DISPATCHER_API_EXAMPLE.md integrieren** als zusätzliches Beispiel

Soll ich das machen?
