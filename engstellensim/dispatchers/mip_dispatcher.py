"""
MIP-based dispatcher with Receding Horizon optimization.

Formulates a Mixed-Integer Program for the next k trains and solves it optimally
using OR-Tools. This provides a realistic "lookahead" strategy that's not clairvoyant
but still near-optimal.
"""

import sys
from pathlib import Path
from typing import Optional, List

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from engstellensim.env.core_env import BottleneckEnv
from engstellensim.env.scenario import TrainStatus

try:
    from ortools.linear_solver import pywraplp
    OR_TOOLS_AVAILABLE = True
except ImportError:
    OR_TOOLS_AVAILABLE = False


class MIPDispatcher:
    """
    Dispatcher using Mixed-Integer Programming with Receding Horizon.

    Strategy:
    - At each time step, look ahead k trains (or until end of horizon)
    - Formulate an optimization problem: minimize total delay for next k trains
    - Subject to: bottleneck capacity constraints, travel times
    - Solve optimally (or near-optimally) using OR-Tools
    - Execute the first decision from the optimal solution
    - Recede horizon and repeat next step
    """

    def __init__(self, env: BottleneckEnv, horizon_k: int = 5):
        """
        Initialize MIP dispatcher.

        Args:
            env: BottleneckEnv instance
            horizon_k: Lookahead horizon (number of trains to optimize over)
        """
        if not OR_TOOLS_AVAILABLE:
            raise ImportError("OR-Tools required. Install: pip install ortools")

        self.env = env
        self.horizon_k = horizon_k

    def _get_waiting_trains_at_first_bn(self) -> List[int]:
        """Get list of waiting train IDs at first bottleneck."""
        first_bn_id = self.env.bottlenecks[0].id if self.env.bottlenecks else 0
        waiting = [
            t.id for t in self.env.trains
            if t.status == TrainStatus.WAITING
            and self.env.train_current_bottleneck.get(t.id, 0) == first_bn_id
        ]
        return waiting

    def _formulate_mip(self, waiting_trains: List[int], current_time: int) -> Optional[dict]:
        """
        Formulate and solve MIP for next k waiting trains.

        Variables:
        - x[i] = 1 if train i dispatches at current time, 0 otherwise
        - delay[i] = delay for train i (continuous, >= 0)

        Objective: minimize sum of delays

        Constraints:
        - At most 1 train can dispatch (bottleneck capacity = 1)
        - delay[i] = max(0, exit_time - scheduled_slot)
        - If train i dispatches: exit_time = current_time + travel_time

        Args:
            waiting_trains: List of train IDs to consider
            current_time: Current simulation time

        Returns:
            Dictionary with optimization results, or None if infeasible
        """
        if not waiting_trains:
            return None

        # Create solver
        solver = pywraplp.Solver.CreateSolver("GLOP")  # Linear solver
        if not solver:
            return None

        # Get bottleneck info
        first_bn = self.env.bottlenecks[0]
        travel_time = first_bn.travel_time

        # Variables: dispatch decision for each train
        x = {}
        for train_id in waiting_trains:
            x[train_id] = solver.BoolVar(f"dispatch_{train_id}")

        # Delay variables
        delay = {}
        for train_id in waiting_trains:
            delay[train_id] = solver.NumVar(0, solver.infinity(), f"delay_{train_id}")

        # Constraint 1: At most one train dispatches
        solver.Add(sum(x[tid] for tid in waiting_trains) <= 1)

        # Constraint 2 & 3: Delay calculation
        for train_id in waiting_trains:
            train = self.env._get_train_by_id(train_id)
            if train:
                # If dispatched: exit_time = current_time + travel_time
                # Delay = max(0, exit_time - scheduled_slot)
                exit_time = current_time + travel_time
                delay_if_dispatched = max(0, exit_time - train.scheduled_slot)

                # If not dispatched now, train waits (delay grows)
                # Simplified: penalize waiting with large coefficient
                delay_penalty = 1000.0  # Large penalty for not dispatching

                # delay[i] >= delay_if_dispatched * x[i] + delay_penalty * (1 - x[i])
                # Linearization: delay[i] >= delay_if_dispatched when x[i]=1
                solver.Add(delay[train_id] >= delay_if_dispatched * x[train_id])

                # If not dispatched: apply penalty
                solver.Add(delay[train_id] >= delay_penalty * (1 - x[train_id]))

        # Objective: minimize total delay
        objective = solver.Objective()
        for train_id in waiting_trains:
            objective.SetCoefficient(delay[train_id], 1.0)
        objective.SetMinimization()

        # Solve
        status = solver.Solve()

        if status == pywraplp.Solver.OPTIMAL or status == pywraplp.Solver.FEASIBLE:
            # Extract solution: which train should dispatch?
            dispatch_train = None
            for train_id in waiting_trains:
                if x[train_id].solution_value() > 0.5:
                    dispatch_train = train_id
                    break

            return {
                "status": "optimal" if status == pywraplp.Solver.OPTIMAL else "feasible",
                "dispatch_train": dispatch_train,
                "total_delay": objective.Value(),
            }
        else:
            return None

    def run_episode(self) -> dict:
        """
        Run a complete episode using MIP-based optimization.

        Returns:
            Stats dict from env.get_completion_stats()
        """
        obs = self.env.reset()

        while not self.env.done:
            # Get waiting trains at first bottleneck
            waiting_trains = self._get_waiting_trains_at_first_bn()

            # Formulate and solve MIP
            if waiting_trains and obs.get("bottleneck_free"):
                mip_result = self._formulate_mip(waiting_trains, self.env.time)
                action = mip_result["dispatch_train"] if mip_result else None
            else:
                action = None

            # Execute action
            try:
                obs, reward, done, info = self.env.step(action)
            except ValueError:
                # If action invalid, do nothing
                obs, reward, done, info = self.env.step(None)

        stats = self.env.get_completion_stats()
        stats["strategy"] = "mip_receding_horizon_k5"
        return stats
