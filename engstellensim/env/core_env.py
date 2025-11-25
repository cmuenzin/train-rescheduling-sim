"""
Multi-bottleneck environment for bottleneck dispatching.

Implements discrete-time simulation of train dispatching through
one or more bottlenecks connected by links.

─────────────────────────────────────────────────────────────────────────────
HINWEIS: Diese Datei wurde mit Unterstützung von KI-Tools erstellt.

Verwendeter Prompt (Oktober 2025):
"Implementiere eine diskrete Zeitsimulationsumgebung für Engstellensteuerung
im Schienenverkehr. Unterstütze mehrere Züge mit Release-Zeiten und Sollzeiten,
eine Engstelle mit Kapazität 1 und Durchlaufzeit, Zustandsübergänge
(NOT_ARRIVED → WAITING → IN_BOTTLENECK → DONE) und step-basierte Simulation.
Liefere ein Beobachtungs-Dict, eine (optionale) Reward-Berechnung für RL und
KPI-Berechnungen (avg_delay, p95, max_delay, completion_rate, utilization)."

KI-Modell: Claude Sonnet 4.5 (Anthropic)
Manuelle Review: Zustandsübergänge, KPI-Berechnung und Edge-Cases verifiziert
Validierung: 15 Unit-Tests in engstellensim/tests/test_env_basic.py bestanden
─────────────────────────────────────────────────────────────────────────────
"""

import copy
from typing import Optional, Dict, Any, Tuple, List
from .scenario import Scenario, Train, TrainStatus


class BottleneckEnv:
    """
    Discrete-time bottleneck environment supporting multiple bottlenecks.

    Linear network structure:
        Approach → BN[0] → Link[0] → BN[1] → Link[1] → BN[2] → Destination

    Trains flow through bottlenecks in sequence.
    """

    def __init__(self, scenario: Scenario):
        """
        Initialize the environment with a scenario.

        Args:
            scenario: A Scenario object defining trains, bottlenecks, and links.
        """
        self.scenario = copy.deepcopy(scenario)
        self.trains = copy.deepcopy(scenario.trains)
        self.bottlenecks = copy.deepcopy(scenario.bottlenecks)
        self.links = copy.deepcopy(scenario.links)

        # For backward compatibility with single-bottleneck code
        self._bottleneck = self.bottlenecks[0] if self.bottlenecks else None

        # State tracking per bottleneck: bottleneck_id -> time when free
        self.bottleneck_occupied_until: Dict[int, int] = {bn.id: -1 for bn in self.bottlenecks}
        self.train_in_bottleneck: Dict[int, Optional[int]] = {bn.id: None for bn in self.bottlenecks}

        # Trains on links: list of (train_id, link_id, arrival_time)
        self.trains_on_links: List[Tuple[int, int, int]] = []

        # Which bottleneck is each train waiting at (or which link is it on)
        self.train_current_bottleneck: Dict[int, int] = {}

        self.time = 0
        self.done = False

    @property
    def bottleneck(self):
        """Backward compatibility: return first bottleneck."""
        return self._bottleneck

    def reset(self) -> Dict[str, Any]:
        """Reset environment to initial state."""
        self.trains = copy.deepcopy(self.scenario.trains)
        self.time = 0
        self.bottleneck_occupied_until = {bn.id: -1 for bn in self.bottlenecks}
        self.train_in_bottleneck = {bn.id: None for bn in self.bottlenecks}
        self.trains_on_links = []
        self.train_current_bottleneck = {}
        self.done = False

        # Initialize trains at first bottleneck if they've arrived
        for train in self.trains:
            if train.status == TrainStatus.NOT_ARRIVED and train.release_time <= self.time:
                train.status = TrainStatus.WAITING
                self.train_current_bottleneck[train.id] = 0

        return self._get_obs()

    def _get_obs(self) -> Dict[str, Any]:
        """Get current observation."""
        # Use first bottleneck for dispatcher decisions
        first_bn_id = self.bottlenecks[0].id if self.bottlenecks else 0
        bottleneck_free = self.bottleneck_occupied_until[first_bn_id] < self.time

        # Trains waiting at first bottleneck
        waiting_trains = [
            t.id for t in self.trains
            if t.status == TrainStatus.WAITING and self.train_current_bottleneck.get(t.id, 0) == first_bn_id
        ]

        train_info = {}
        for train in self.trains:
            delay = 0
            if train.status == TrainStatus.DONE:
                delay = max(0, train.exit_time - train.scheduled_slot)
            elif train.status in (TrainStatus.IN_BOTTLENECK, TrainStatus.WAITING):
                delay = max(0, self.time - train.scheduled_slot)

            train_info[train.id] = {
                "status": train.status.value,
                "release_time": train.release_time,
                "scheduled_slot": train.scheduled_slot,
                "current_delay": delay,
                "current_bottleneck": self.train_current_bottleneck.get(train.id, -1),
            }

        return {
            "time": self.time,
            "bottleneck_free": bottleneck_free,
            "waiting_trains": waiting_trains,
            "train_info": train_info,
            "num_bottlenecks": len(self.bottlenecks),
        }

    def step(self, action: Optional[int]) -> Tuple[Dict[str, Any], float, bool, Dict[str, Any]]:
        """
        Execute one discrete time step.

        Sequence:
        1. Advance time
        2. Complete bottleneck traversals
        3. Release trains arriving at approach
        4. Move trains on links to next bottleneck
        5. Dispatch action (send train from first bottleneck)
        6. Check termination
        """
        if self.done:
            raise RuntimeError("Episode already done. Call reset() to start a new episode.")

        info = {}
        reward = 0.0

        # 1. Advance time
        self.time += 1

        # 2. Complete bottleneck traversals
        for bn in self.bottlenecks:
            if self.train_in_bottleneck[bn.id] is not None:
                train_id = self.train_in_bottleneck[bn.id]
                train = self._get_train_by_id(train_id)
                if self.bottleneck_occupied_until[bn.id] <= self.time:
                    train.exit_time = self.time

                    # Is there a next bottleneck?
                    next_bn_idx = bn.id + 1
                    if next_bn_idx < len(self.bottlenecks):
                        # Find the link from this bottleneck to next
                        link = None
                        for l in self.links:
                            if l.from_bottleneck == bn.id and l.to_bottleneck == next_bn_idx:
                                link = l
                                break

                        if link:
                            # Train goes on link
                            arrival_time = self.time + link.travel_time
                            self.trains_on_links.append((train_id, link.id, arrival_time))
                            train.status = TrainStatus.WAITING  # Waiting on link
                            self.train_current_bottleneck[train_id] = -1  # Mark as on link, not at bottleneck
                            info[f"train_{train_id}_departed_bn_{bn.id}"] = next_bn_idx
                        else:
                            # No link found, mark as done (shouldn't happen in well-formed scenario)
                            train.status = TrainStatus.DONE
                            delay = max(0, train.exit_time - train.scheduled_slot)
                            reward += 10.0 - delay * 0.5
                            info["completed_train"] = train_id
                            info["train_delay"] = delay
                    else:
                        # No next bottleneck = destination reached
                        train.status = TrainStatus.DONE
                        delay = max(0, train.exit_time - train.scheduled_slot)
                        reward += 10.0 - delay * 0.5
                        info["completed_train"] = train_id
                        info["train_delay"] = delay

                    self.bottleneck_occupied_until[bn.id] = -1
                    self.train_in_bottleneck[bn.id] = None

        # 3. Release trains arriving at approach (first bottleneck)
        for train in self.trains:
            if train.status == TrainStatus.NOT_ARRIVED and train.release_time <= self.time:
                train.status = TrainStatus.WAITING
                self.train_current_bottleneck[train.id] = 0

        # 4. Move trains from links to bottlenecks
        remaining_on_links = []
        for train_id, link_id, arrival_time in self.trains_on_links:
            if arrival_time <= self.time:
                # Train arrives at next bottleneck
                train = self._get_train_by_id(train_id)
                link = next((l for l in self.links if l.id == link_id), None)
                if link:
                    next_bn = link.to_bottleneck
                    train.current_bottleneck = next_bn  # Track where it is
                    self.train_current_bottleneck[train_id] = next_bn
                    info[f"train_{train_id}_arrived_bn_{next_bn}"] = self.time
            else:
                remaining_on_links.append((train_id, link_id, arrival_time))

        self.trains_on_links = remaining_on_links

        # 5. Dispatch action (at first bottleneck)
        first_bn_id = self.bottlenecks[0].id if self.bottlenecks else 0
        if action is not None:
            train = self._get_train_by_id(action)
            if train is None:
                raise ValueError(f"No train with ID {action}")

            if train.status != TrainStatus.WAITING:
                raise ValueError(
                    f"Train {action} is in status {train.status.value}, "
                    "only WAITING trains can be dispatched"
                )

            if self.train_current_bottleneck.get(action, 0) != first_bn_id:
                raise ValueError(
                    f"Train {action} is not at first bottleneck (at BN {self.train_current_bottleneck.get(action)})"
                )

            if self.bottleneck_occupied_until[first_bn_id] >= self.time:
                raise ValueError(
                    f"Bottleneck {first_bn_id} is occupied until time {self.bottleneck_occupied_until[first_bn_id]}, "
                    f"cannot dispatch at time {self.time}"
                )

            # Dispatch train
            bn = self.bottlenecks[0]
            train.status = TrainStatus.IN_BOTTLENECK
            train.entry_time = self.time
            self.bottleneck_occupied_until[first_bn_id] = self.time + bn.travel_time
            self.train_in_bottleneck[first_bn_id] = action
            info["dispatched_train"] = action

        # 5b. Auto-dispatch at non-first bottlenecks (FCFS rule)
        # For two-bottleneck network: BN1 (Bahnhof) auto-accepts trains from BN0 (Engstelle)
        for bn in self.bottlenecks[1:]:  # Skip first bottleneck (Engstelle)
            if self.train_in_bottleneck[bn.id] is None and self.bottleneck_occupied_until[bn.id] < self.time:
                # Bottleneck is free, dispatch next waiting train (FCFS)
                waiting_at_this_bn = [
                    t for t in self.trains
                    if t.status == TrainStatus.WAITING and self.train_current_bottleneck.get(t.id, 0) == bn.id
                ]
                if waiting_at_this_bn:
                    selected = min(waiting_at_this_bn, key=lambda t: (t.release_time, t.id))
                    selected.status = TrainStatus.IN_BOTTLENECK
                    selected.entry_time = self.time
                    self.bottleneck_occupied_until[bn.id] = self.time + bn.travel_time
                    self.train_in_bottleneck[bn.id] = selected.id
                    info[f"auto_dispatched_train_{selected.id}_at_bn_{bn.id}"] = True

        # 6. Reward for not idling
        first_bn = self.bottlenecks[0]
        waiting_count = len([
            t for t in self.trains
            if t.status == TrainStatus.WAITING and self.train_current_bottleneck.get(t.id, 0) == first_bn.id
        ])
        if (
            action is None
            and self.bottleneck_occupied_until[first_bn.id] < self.time
            and waiting_count > 0
        ):
            reward -= 1.0

        # 7. Check termination
        all_done = all(t.status == TrainStatus.DONE for t in self.trains)
        if all_done or self.time >= self.scenario.time_horizon:
            self.done = True

        obs = self._get_obs()
        return obs, reward, self.done, info

    def _get_train_by_id(self, train_id: int) -> Optional[Train]:
        """Get train object by ID."""
        for train in self.trains:
            if train.id == train_id:
                return train
        return None

    def get_completion_stats(self) -> Dict[str, Any]:
        """Calculate KPIs after simulation ends."""
        completed = [t for t in self.trains if t.status == TrainStatus.DONE]
        delays = [max(0, t.exit_time - t.scheduled_slot) for t in completed]

        # Calculate FAIR utilization based on actual completion time (not time_horizon)
        # utilization = (total_processing_time) / (time until last train exits)
        # This is fair across all strategies regardless of when they decide to stop
        if completed:
            last_exit_time = max(t.exit_time for t in completed)
            total_processing_time = len(completed) * self.bottlenecks[0].travel_time if self.bottlenecks else 0
            # Use last_exit_time instead of self.time (which may be much larger for RL)
            utilization = (total_processing_time / max(last_exit_time, 1)) if last_exit_time > 0 else 0.0
        else:
            last_exit_time = 0
            utilization = 0.0

        if not delays:
            return {
                "total_trains": len(self.trains),
                "completed_trains": 0,
                "completion_rate": 0.0,
                "avg_delay": 0.0,
                "p95_delay": 0.0,
                "max_delay": 0.0,
                "throughput": 0.0,
                "utilization": utilization,
                "last_exit_time": last_exit_time,
                "final_time": self.time,
                "num_bottlenecks": len(self.bottlenecks),
                "raw_delays": [],
            }

        delays.sort()
        p95_idx = max(0, int(len(delays) * 0.95) - 1)
        p95_delay = delays[p95_idx]

        return {
            "total_trains": len(self.trains),
            "completed_trains": len(completed),
            "completion_rate": len(completed) / len(self.trains),
            "avg_delay": sum(delays) / len(delays),
            "p95_delay": p95_delay,
            "max_delay": max(delays),
            "throughput": len(completed) / max(self.time, 1),
            "utilization": utilization,
            "last_exit_time": last_exit_time,
            "final_time": self.time,
            "num_bottlenecks": len(self.bottlenecks),
            "raw_delays": delays,  # For multi-seed p95 recalculation
        }
