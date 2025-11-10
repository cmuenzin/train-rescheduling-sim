# Dispatcher API Beispiel für Thesis

## Format-Klarstellung

Die Observation ist **NICHT JSON**, sondern ein **Python Dictionary** (dict). Dies ist eine sehr häufige Repräsentation in Python und kann leicht zu JSON konvertiert werden.

---

## Beispiel: Observation Format

Dies ist die Information, die der `dispatch()`-Methode vom Environment zur Verfügung gestellt wird:

```python
# Zeitstempel: t = 5
observation = {
    "time": 5,
    "bottleneck_free": True,
    "waiting_trains": [2, 4, 7],
    "train_info": {
        0: {
            "status": "done",
            "release_time": 0,
            "scheduled_slot": 5,
            "current_delay": 2,      # Zug 0 ist 2 Minuten verspätet
            "current_bottleneck": -1
        },
        1: {
            "status": "in_bottleneck",
            "release_time": 1,
            "scheduled_slot": 6,
            "current_delay": 0,      # Noch pünktlich
            "current_bottleneck": 0
        },
        2: {
            "status": "waiting",
            "release_time": 2,
            "scheduled_slot": 12,
            "current_delay": 0,
            "current_bottleneck": 0
        },
        3: {
            "status": "not_arrived",
            "release_time": 8,
            "scheduled_slot": 15,
            "current_delay": 0,
            "current_bottleneck": -1
        },
        4: {
            "status": "waiting",
            "release_time": 3,
            "scheduled_slot": 10,
            "current_delay": 0,      # Soll-Zeit noch nicht vorbei
            "current_bottleneck": 0
        },
        5: {
            "status": "waiting",
            "release_time": 4,
            "scheduled_slot": 11,
            "current_delay": 0,
            "current_bottleneck": 0
        },
        # ... weitere Züge ...
        7: {
            "status": "waiting",
            "release_time": 1,
            "scheduled_slot": 8,
            "current_delay": 0,
            "current_bottleneck": 0
        }
    }
}
```

---

## Beispiel: Dispatcher Implementation

Ein typischer Dispatcher nutzt diese Observation so:

```python
class ExampleDispatcher:
    def dispatch(self, observation: dict) -> Optional[int]:
        """
        Entscheidet, welcher Zug dispatched wird.
        
        Args:
            observation: Aktuelle Systembeobachtung (dict)
        
        Returns:
            train_id: Die ID des zu dispatchenden Zuges
            None: Wenn kein Zug dispatched werden soll
        """
        # Prüfe ob Engstelle frei
        if not observation["bottleneck_free"]:
            return None
        
        # Hole wartende Züge
        waiting_train_ids = observation["waiting_trains"]
        if not waiting_train_ids:
            return None
        
        # Hole detaillierte Info zu wartenden Zügen
        train_info = observation["train_info"]
        
        # Beispiel 1: FCFS (First Come First Served)
        # → Zug mit niedrigster release_time
        best_train = min(
            waiting_train_ids,
            key=lambda tid: train_info[tid]["release_time"]
        )
        return best_train
        
        # Beispiel 2: EDD (Earliest Due Date)
        # → Zug mit niedrigster scheduled_slot (Soll-Zeit)
        # best_train = min(
        #     waiting_train_ids,
        #     key=lambda tid: train_info[tid]["scheduled_slot"]
        # )
        # return best_train
        
        # Beispiel 3: Most Urgent (höchste aktuelle Verzögerung)
        # → Zug mit höchster current_delay
        # best_train = max(
        #     waiting_train_ids,
        #     key=lambda tid: train_info[tid]["current_delay"]
        # )
        # return best_train
```

---

## Observations-Felder erklärt

### Top-Level Felder:

| Feld | Typ | Beschreibung |
|------|-----|-------------|
| `time` | `int` | Aktueller Simulationszeitschritt (Minuten) |
| `bottleneck_free` | `bool` | `True` wenn Engstelle frei, `False` wenn besetzt |
| `waiting_trains` | `List[int]` | IDs der Züge, die warten (Liste) |
| `train_info` | `Dict[int, Dict]` | Detaillierte Info pro Zug |

### Train-Info Felder (pro Zug):

| Feld | Typ | Beschreibung |
|------|-----|-------------|
| `status` | `str` | `"not_arrived"`, `"waiting"`, `"in_bottleneck"`, oder `"done"` |
| `release_time` | `int` | Ankunftszeit des Zuges (ist bereits angekommen wenn ≤ `time`) |
| `scheduled_slot` | `int` | Geplante/Sollzeit für Engstelle-Passieren |
| `current_delay` | `int` | Aktuelle Verzögerung: `max(0, time - scheduled_slot)` oder bei fertigem Zug: `exit_time - scheduled_slot` |
| `current_bottleneck` | `int` | Welche Engstelle: `-1` = noch nicht angekommen, `0`, `1`, `2` = Engstellen-ID |

---

## Praktisches Beispiel: Komplette Episode

```python
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.config.scenario_loader import YAMLScenarioLoader

# Lade Szenario
loader = YAMLScenarioLoader()
scenario = loader.load_scenario("a", seed=42)

# Erstelle Environment
env = BottleneckEnv(scenario)

# Episode starten
obs = env.reset()

# Simulationsschleife
done = False
episode_rewards = 0

while not done:
    # 1. Aktuelle Observation anschauen
    print(f"Time {obs['time']}: Bottleneck free = {obs['bottleneck_free']}")
    print(f"  Waiting trains: {obs['waiting_trains']}")
    
    # 2. Dispatcher trifft Entscheidung
    dispatcher = ExampleDispatcher()
    train_to_dispatch = dispatcher.dispatch(obs)
    
    # 3. Environment führt Aktion aus
    obs, reward, done, info = env.step(train_to_dispatch)
    episode_rewards += reward
    
    print(f"  → Dispatched train: {train_to_dispatch}")
    print(f"  Reward: {reward}\n")

# 4. Ergebnisse abrufen
stats = env.get_completion_stats()
print(f"Episode finished!")
print(f"Completion rate: {stats['completion_rate']:.1%}")
print(f"Avg delay: {stats['avg_delay']:.2f} minutes")
print(f"Max delay: {stats['max_delay']:.2f} minutes")
```

---

## JSON-Export (wenn nötig)

Falls du die Observation als JSON exportieren möchtest (z.B. für Logging oder externe Tools):

```python
import json

# observation ist ein Python dict
observation_json = json.dumps(observation, indent=2)
print(observation_json)

# Ergebnis:
# {
#   "time": 5,
#   "bottleneck_free": true,
#   "waiting_trains": [2, 4, 7],
#   "train_info": {
#     "0": {
#       "status": "done",
#       "release_time": 0,
#       "scheduled_slot": 5,
#       "current_delay": 2,
#       "current_bottleneck": -1
#     },
#     ...
#   }
# }
```

---

## Anmerkung für die Thesis

In deiner Thesis kannst du schreiben:

> Die Observation wird als strukturiertes Dictionary (dict in Python, konzeptionell äquivalent zu JSON) bereitgestellt. Ein Beispiel zeigt Tabelle/Listing [X]:
> 
> **Observation zum Zeitpunkt t=5:**
> - `time`: 5 (Aktueller Simulationsschritt)
> - `bottleneck_free`: true (Engstelle ist frei)
> - `waiting_trains`: [2, 4, 7] (Züge 2, 4 und 7 warten)
> - `train_info`: Detaillierte Informationen zu jedem Zug mit `status`, `release_time`, `scheduled_slot`, `current_delay`, `current_bottleneck`

Dies macht deutlich, dass **alle Dispatcher denselben Informationsstand** erhalten.
