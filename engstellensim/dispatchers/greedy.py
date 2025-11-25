"""
Greedy dispatching strategies for bottleneck scheduling.

Provides simple, deterministic heuristics:
- FCFS (First-Come-First-Served): dispatch trains in order of arrival
- EDD (Earliest Due Date): dispatch trains by their scheduled_slot

─────────────────────────────────────────────────────────────────────────────
HINWEIS: Diese Datei wurde mit Unterstützung von KI-Tools erstellt.

Verwendeter Prompt (Oktober 2025):
"Implementiere zwei greedy Dispatching-Strategien für Engstellen-Scheduling:
1. FCFS: Wähle Zug mit frühester release_time
2. EDD: Wähle Zug mit frühester scheduled_slot (Jackson's Rule)

Beide sollen durch wartende Züge iterieren, einen basierend auf der Strategie
auswählen und die train_id zurückgeben. Implementiere auch eine run_episode()
Methode für vollständige Simulation mit KPI-Berechnung."

KI-Modell: Claude Sonnet 4.5 (Anthropic)
Manuelle Review: Korrektheit von FCFS und EDD gemäß Scheduling-Theorie verifiziert
Validierung: Durch 96 Benchmark-Evaluationen getestet
─────────────────────────────────────────────────────────────────────────────
"""

from typing import Optional
from engstellensim.env.core_env import BottleneckEnv
from engstellensim.env.scenario import TrainStatus


class GreedyDispatcher:
    """Base class for greedy dispatchers."""

    def __init__(self, env: BottleneckEnv, strategy: str = "fcfs"):
        """
        Initialize dispatcher.

        Args:
            env: BottleneckEnv instance
            strategy: "fcfs" or "edd"
        """
        self.env = env
        self.strategy = strategy.lower()
        if self.strategy not in ("fcfs", "edd"):
            raise ValueError(f"Unknown strategy: {self.strategy}")

    def dispatch(self) -> Optional[int]:
        """
        Select a train to dispatch based on strategy.

        Returns:
            Train ID to dispatch, or None if no train should be dispatched.
        """
        # Get first bottleneck ID
        first_bn_id = self.env.bottlenecks[0].id if self.env.bottlenecks else 0
        
        # Only consider trains waiting at the first bottleneck
        waiting_trains = [
            t for t in self.env.trains 
            if t.status == TrainStatus.WAITING 
            and self.env.train_current_bottleneck.get(t.id, 0) == first_bn_id
        ]

        if not waiting_trains:
            return None

        if self.strategy == "fcfs":
            # First-Come-First-Served: earliest release_time, then by ID
            selected = min(waiting_trains, key=lambda t: (t.release_time, t.id))
        elif self.strategy == "edd":
            # Earliest Due Date: earliest scheduled_slot, then by ID
            selected = min(waiting_trains, key=lambda t: (t.scheduled_slot, t.id))
        else:
            raise ValueError(f"Unknown strategy: {self.strategy}")

        return selected.id

    def run_episode(self) -> dict:
        """
        Run a complete episode using this dispatcher.

        Returns:
            Stats dict from env.get_completion_stats()
        """
        obs = self.env.reset()

        while not self.env.done:
            # Get action from current observation (only dispatch trains at first BN)
            waiting_at_first_bn = obs.get("waiting_trains", [])
            
            if not waiting_at_first_bn:
                action = None
            else:
                # Select based on strategy
                trains_to_consider = [
                    t for t in self.env.trains if t.id in waiting_at_first_bn
                ]
                
                if self.strategy == "fcfs":
                    selected = min(trains_to_consider, key=lambda t: (t.release_time, t.id))
                elif self.strategy == "edd":
                    selected = min(trains_to_consider, key=lambda t: (t.scheduled_slot, t.id))
                else:
                    raise ValueError(f"Unknown strategy: {self.strategy}")
                
                action = selected.id

            # Check if bottleneck is free before dispatching
            if action is not None and not obs["bottleneck_free"]:
                action = None

            obs, reward, done, info = self.env.step(action)

        stats = self.env.get_completion_stats()
        stats["strategy"] = self.strategy
        return stats
