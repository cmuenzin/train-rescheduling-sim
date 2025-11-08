"""Adaptive dispatcher that learns from environment state."""

from engstellensim.env.core_env import BottleneckEnv
from engstellensim.env.scenario import TrainStatus
from typing import Optional


class AdaptiveDispatcher:
    """
    Dispatcher that adapts strategy based on environment state.
    
    Strategies:
    - Congestion Mode (queue > threshold): FCFS to reduce backlog
    - Normal Mode (queue manageable): EDD to minimize delays
    - Sparse Mode (few trains): FCFS for fairness
    
    Use case: Dynamic scheduling, load balancing, adaptive control
    """
    
    def __init__(self, congestion_threshold: int = 5):
        """
        Initialize adaptive dispatcher.
        
        Args:
            congestion_threshold: Queue length threshold for congestion mode
        """
        self.congestion_threshold = congestion_threshold
        self.strategy_history = []
        self.mode = "normal"
    
    def decide(self, env: BottleneckEnv) -> int:
        """
        Decide which train to dispatch based on adaptive strategy.
        
        Returns:
            Train ID to dispatch, or -1 if no trains waiting
        """
        # Check if bottleneck is free
        first_bn_id = env.bottlenecks[0].id if env.bottlenecks else 0
        if env.bottleneck_occupied_until[first_bn_id] >= env.time:
            return -1  # Bottleneck occupied
        
        waiting = self._get_waiting_trains(env)
        
        if not waiting:
            self.mode = "sparse"
            return -1
        
        queue_length = len(waiting)
        time_remaining = env.scenario.time_horizon - env.time
        trains_remaining = len([
            t for t in env.trains 
            if t.status != TrainStatus.DONE
        ])
        
        # Determine mode based on queue and time pressure
        if queue_length > self.congestion_threshold:
            self.mode = "congestion"
            strategy = "fcfs"
        elif queue_length <= 1:
            self.mode = "sparse"
            strategy = "fcfs"
        else:
            self.mode = "normal"
            strategy = "edd"
        
        # Record strategy
        self.strategy_history.append({
            "time": env.time,
            "mode": self.mode,
            "queue_length": queue_length,
            "strategy": strategy
        })
        
        # Apply strategy
        if strategy == "fcfs":
            # First Come, First Served
            selected = min(waiting, key=lambda t: t.release_time)
        else:  # edd
            # Earliest Due Date
            selected = min(waiting, key=lambda t: t.scheduled_slot)
        
        return selected.id
    
    def _get_waiting_trains(self, env: BottleneckEnv):
        """Get list of trains currently waiting for bottleneck."""
        return [
            t for t in env.trains 
            if t.status == TrainStatus.WAITING
        ]
    
    def get_strategy_stats(self) -> dict:
        """Get statistics about strategy usage."""
        if not self.strategy_history:
            return {
                "congestion_count": 0,
                "normal_count": 0,
                "sparse_count": 0,
                "total_decisions": 0,
                "congestion_ratio": 0.0,
            }
        
        total = len(self.strategy_history)
        congestion_count = sum(
            1 for s in self.strategy_history 
            if s["mode"] == "congestion"
        )
        normal_count = sum(
            1 for s in self.strategy_history 
            if s["mode"] == "normal"
        )
        sparse_count = sum(
            1 for s in self.strategy_history 
            if s["mode"] == "sparse"
        )
        
        return {
            "congestion_count": congestion_count,
            "normal_count": normal_count,
            "sparse_count": sparse_count,
            "total_decisions": total,
            "congestion_ratio": congestion_count / total if total > 0 else 0.0,
        }
    
    def reset_stats(self):
        """Reset dispatcher statistics."""
        self.strategy_history = []
