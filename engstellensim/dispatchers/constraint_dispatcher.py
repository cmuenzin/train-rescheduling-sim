"""Constraint-based dispatcher for hard SLA enforcement."""

from engstellensim.env.core_env import BottleneckEnv
from engstellensim.env.scenario import TrainStatus
from typing import Optional


class ConstraintDispatcher:
    """
    Dispatcher that respects hard constraints and SLA requirements.
    
    Dispatch Priority:
    1. Trains violating SLA (past deadline) - minimize impact
    2. Trains at risk (close to deadline) - prevent violation
    3. Trains safe (far from deadline) - EDD order
    
    Use case: Railway SLA compliance, critical service level agreements
    """
    
    def __init__(self, sla_margin: int = 0):
        """
        Initialize constraint dispatcher.
        
        Args:
            sla_margin: Grace period before marking SLA as violated (minutes)
        """
        self.sla_margin = sla_margin
        self.violations = 0
        self.near_misses = 0
    
    def decide(self, env: BottleneckEnv) -> int:
        """
        Decide which train to dispatch based on constraint satisfaction.
        
        Returns:
            Train ID to dispatch, or -1 if no trains waiting
        """
        # Check if bottleneck is free
        first_bn_id = env.bottlenecks[0].id if env.bottlenecks else 0
        if env.bottleneck_occupied_until[first_bn_id] >= env.time:
            return -1  # Bottleneck occupied
        
        waiting = self._get_waiting_trains(env)
        
        if not waiting:
            return -1
        
        # Priority 1: Trains violating SLA (past deadline + margin)
        violating = [
            t for t in waiting 
            if t.scheduled_slot < env.time - self.sla_margin
        ]
        if violating:
            # Dispatch most violating train (earliest deadline)
            selected = min(violating, key=lambda t: t.scheduled_slot)
            self.violations += 1
            return selected.id
        
        # Priority 2: Trains at risk (within 3 minutes of deadline)
        at_risk = [
            t for t in waiting 
            if t.scheduled_slot < env.time + 3
        ]
        if at_risk:
            # Dispatch earliest deadline to prevent violation
            selected = min(at_risk, key=lambda t: t.scheduled_slot)
            self.near_misses += 1
            return selected.id
        
        # Priority 3: Safe trains - use EDD (Earliest Due Date)
        return min(waiting, key=lambda t: t.scheduled_slot).id
    
    def _get_waiting_trains(self, env: BottleneckEnv):
        """Get list of trains currently waiting for bottleneck."""
        return [
            t for t in env.trains 
            if t.status == TrainStatus.WAITING
        ]
    
    def get_stats(self) -> dict:
        """Get dispatcher statistics."""
        return {
            "violations": self.violations,
            "near_misses": self.near_misses,
        }
    
    def reset_stats(self):
        """Reset dispatcher statistics."""
        self.violations = 0
        self.near_misses = 0
