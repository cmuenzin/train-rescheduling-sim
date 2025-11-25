"""
Greedy dispatching strategies for bottleneck scheduling.

Provides simple, deterministic heuristics:
- FCFS (First-Come-First-Served): dispatch trains in order of arrival
- EDD (Earliest Due Date): dispatch trains by their scheduled_slot

AI-GENERATED CODE
-----------------
Prompt: "Implement two greedy dispatching strategies for bottleneck scheduling:
1. FCFS: Select train with earliest release_time
2. EDD: Select train with earliest scheduled_slot (Jackson's Rule)

Both should iterate through waiting trains, select one based on the strategy,
and return the train_id. Include a run_episode() method that executes a full
simulation and returns KPIs."

Model: Claude 3.5 Sonnet
Generated: November 2024
Review: Verified correct implementation of FCFS and EDD according to scheduling theory
Testing: Validated through benchmark evaluations (36 scenarios)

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
