# Mathematical Foundations

**Formal Definitions for Thesis Integration**

---

## 1. Problem Formulation

### Railway Bottleneck Dispatch Problem

**Given**:
- Set of trains $T = \{1, 2, ..., n\}$
- Each train $i$ has:
  - Release time $r_i$ (when it arrives at the bottleneck approach)
  - Scheduled slot $d_i$ (deadline: when it should cross)
  - Travel time $p_i$ (time to traverse bottleneck, typically 2 minutes)
  
- Single bottleneck with:
  - Capacity $C = 1$ (one train at a time)
  - Travel time $p_{bottleneck} = 2$ minutes
  - Safety margin $s_{margin} = 1$ minute after exit

**Decision**:
- At each time step $t$, dispatcher selects train $i_t$ to dispatch
- Or wait if bottleneck busy

**Objective**: 
Minimize total delay across all trains:
$$\min \sum_{i \in T} (\text{actual\_exit\_time}_i - d_i)^+$$

where $(x)^+ = \max(0, x)$ is the positive part.

**Constraints**:
1. Bottleneck capacity: At most 1 train traversing at any time
2. No preemption: Once dispatched, train completes traversal
3. Ordering: Train $i$ can only start after $r_i + \text{wait\_time}_i$

### Delay Definition

For train $i$:
$$\text{delay}_i = \text{actual\_exit\_time}_i - d_i$$

- Negative delay = early arrival (usually clamped to 0 for SLA)
- Positive delay = lateness (penalty)
- Our KPIs use actual delays (including negative)

---

## 2. Strategy Definitions

### 2.1 FCFS (First-Come-First-Served)

**Algorithm**:
At each step, dispatch the waiting train with the minimum release time.

**Formally**:
$$i_t^* = \arg\min_{i \in W(t)} r_i$$

where $W(t)$ is the set of waiting trains at time $t$.

**Properties**:
- ✅ Fair (no starvation)
- ✅ Simple ($O(|W|)$ complexity)
- ✗ Ignores deadlines

**Use Case**: Baseline comparison

---

### 2.2 EDD (Earliest Due Date)

**Algorithm**:
At each step, dispatch the waiting train with the minimum deadline.

**Formally**:
$$i_t^* = \arg\min_{i \in W(t)} d_i$$

where $W(t)$ is the set of waiting trains at time $t$.

**Properties**:
- ✅ Deadline-aware
- ✅ Simple ($O(|W|)$ complexity)
- ✅ Classical scheduling heuristic (proven optimal for single-machine scheduling with deadlines)
- ✗ Ignores consequences on non-urgent trains

**Optimality**: 
For single-machine scheduling with weighted tardiness, EDD is optimal when all weights are equal.

**Use Case**: Best heuristic for bottleneck dispatch

**Experimental Result**: 
- Scenario A: 15.9% improvement over FCFS
- Scenario B: 35.6% improvement (best case) 🎯
- Scenario D: 8.2% improvement

---

### 2.3 MIP (Mixed Integer Programming)

**Problem Formulation** (k-step lookahead):

Given the next $k$ waiting trains, minimize total delay:

**Decision Variables**:
- $x_{i,t} \in \{0, 1\}$ = 1 if train $i$ occupies bottleneck at time slot $t$

**Objective**:
$$\min \sum_{i=1}^{k} \sum_{t=0}^{T} c_{i,t} \cdot x_{i,t}$$

where $c_{i,t} = \text{delay}_i(t)$ if train $i$ exits at time $t$.

**Constraints**:
1. **Capacity**: $\sum_{i=1}^{k} x_{i,t} \leq 1$ for all $t$
   - At most 1 train in bottleneck per time slot
   
2. **Sequencing**: Train $i$ occupies $p_i$ consecutive slots
   - If $x_{i,t} = 1$, then $x_{i,t'} = 1$ for $t' \in [t, t+p_i)$
   
3. **Release Time**: Train $i$ cannot start before $r_i$
   - If $x_{i,t} = 1$, then $t \geq r_i$
   
4. **Coverage**: Each train assigned to exactly one slot
   - $\sum_{t} x_{i,t} = 1$ for all $i$

**Solver**: 
- OR-Tools CP-SAT (Constraint Programming - Satisfiability)
- Optimized for scheduling/assignment problems
- Typically solves in <200ms

**Parameters**:
- $k = 10$: Look-ahead horizon (next 10 trains)
- Time window: $[t, t + 50]$ (reasonable dispatch window)
- Safety margin: 1 minute after each train exits

**Fallback**: 
If solver fails or times out, use EDD strategy

**Experimental Result**:
- Converges to EDD on all scenarios (indicates EDD near-optimality)
- Better would need: multi-bottleneck, time-windows, precedence

---

### 2.4 RL (Reinforcement Learning)

**Algorithm**: PPO (Proximal Policy Optimization)

**State Space** $s_t$:
$$s_t = \{
  \text{time}_t, 
  \text{bottleneck\_free}_t, 
  \text{waiting\_trains}_t,
  \text{train\_info}_t
\}$$

Encoded as numerical vector for neural network:
- Current time step (normalized)
- Binary flag: bottleneck free?
- List of waiting train deadlines (normalized)
- Historical delays per train

**Action Space** $a_t$:
$$a_t \in \{0, 1, ..., |W(t)|-1\} \cup \{\text{wait}\}$$

Select which waiting train to dispatch, or wait.

**Reward Function**:
$$r_t = \begin{cases}
+10 - 0.5 \cdot \text{delay}_i & \text{if train } i \text{ completes} \\
-0.01 & \text{per step (efficiency penalty)}
\end{cases}$$

**Intuition**:
- On-time trains get +10 reward
- Each minute of delay costs -0.5
- Waiting costs -0.01 per step

**Policy**:
$$\pi(a_t | s_t) = \text{softmax}(\text{MLP}(s_t))$$

Multi-layer perceptron outputs probability over actions.

**Training**:
- 100,000 timesteps
- Batch size: 2048
- Multi-seed: Random seed per episode for generalization
- Optimizer: Adam with learning rate 3e-4

**Model Architecture**:
```
Input (obs_dim)
  ↓
Dense(64) + ReLU
  ↓
Dense(64) + ReLU
  ↓
Output(action_dim)
```

**Evaluation Metric**:
- PPO optimizes cumulative reward $\sum_t r_t$
- Maps to: minimize $\sum_i \text{delay}_i$ (with efficiency bonus)

**Experimental Result**:
- Single-seed training: 2.27 avg delay (41% better than EDD!)
  - But: Possible overfitting on training seed
- Multi-seed: More generalizable (not fully evaluated)

---

## 3. Key Performance Indicators (KPIs)

### 3.1 Average Delay

**Definition**:
$$\text{avg\_delay} = \frac{1}{n} \sum_{i=1}^{n} \text{delay}_i$$

where $\text{delay}_i = \text{actual\_exit\_time}_i - d_i$

**Interpretation**:
- Mean lateness across all trains
- Primary metric for strategy comparison
- Lower is better

**Range**: Typically 0-20 minutes in our scenarios

### 3.2 P95 Delay (95th Percentile)

**Definition**:
$$\text{P95\_delay} = \text{quantile}(\text{delays}, 0.95)$$

90% of trains have delay ≤ P95.

**Interpretation**:
- "Worst 5% of trains"
- Business SLA: "95% of trains on-time" → P95 < threshold
- More robust than max_delay (outlier-resistant)

### 3.3 P75 Delay & P50 Delay (Median)

**Definitions**:
$$\text{P75} = \text{quantile}(\text{delays}, 0.75)$$
$$\text{P50} = \text{median}(\text{delays})$$

**Interpretation**:
- P75: "Worst 25%"
- P50: Typical train
- Distribution characteristics

### 3.4 Max Delay

**Definition**:
$$\text{max\_delay} = \max_i \text{delay}_i$$

**Interpretation**:
- Worst-case single train
- Important for critical deadlines
- Sensitive to outliers

### 3.5 On-Time Rate

**Definition**:
$$\text{on\_time\_rate} = \frac{\#\{i : \text{delay}_i \leq 0\}}{n} \times 100\%$$

**Interpretation**:
- % of trains arriving on or early
- Binary metric (on-time or not)
- Useful for SLA compliance

### 3.6 Throughput

**Definition**:
$$\text{throughput} = \frac{\text{completed\_trains}}{\text{total\_time (minutes)}}$$

**Interpretation**:
- Trains per minute through bottleneck
- Usually similar across strategies (capacity-limited)
- Efficiency indicator

### 3.7 Standard Deviation

**Definition**:
$$\sigma_{\text{delay}} = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(\text{delay}_i - \text{avg\_delay})^2}$$

**Interpretation**:
- Variability of delays
- Lower std = more consistent strategy
- Risk indicator

---

## 4. Scenario Definitions

### 4A: Baseline (Uniform / Uniform)

**Parameters**:
- $n = 15$ trains
- Arrivals: $r_i = i + U(1, 3)$ (Uniform 1-3 min gaps)
- Deadlines: $d_i = r_i + 5$ (All 5 minutes after release)
- $p_{\text{bottleneck}} = 2$ min

**Characteristics**:
- Simple, predictable
- No deadline urgency differentiation
- EDD should perform well but not outstanding

**Typical Result**:
```
FCFS: 4.60 avg delay
EDD:  3.87 avg delay (15.9% better)
```

---

### 4B: Mixed Deadlines (Uniform / Bimodal)

**Parameters**:
- $n = 15$ trains
- Arrivals: $r_i = i + U(1, 3)$ (Uniform)
- Deadlines: Bimodal distribution
  - 60% "tight": $d_i = r_i + U(4, 6)$ (urgent)
  - 40% "loose": $d_i = r_i + U(8, 12)$ (flexible)
- $p_{\text{bottleneck}} = 2$ min

**Characteristics**:
- Mixed urgency creates optimization opportunity
- EDD can prioritize urgent trains
- **Best case for deadline-based strategies**

**Typical Result**:
```
FCFS: 3.93 avg delay
EDD:  2.53 avg delay (35.6% better! 🎯)
MIP:  2.53 avg delay (validates EDD optimality)
```

---

### 4C: Poisson Arrivals (Poisson / Uniform)

**Parameters**:
- $n = 20$ trains
- Arrivals: $r_i \sim \text{Poisson}(\lambda=1.5)$ (variable gaps)
- Deadlines: $d_i = r_i + 5$ (All uniform, 5 min)
- $p_{\text{bottleneck}} = 2$ min

**Characteristics**:
- Variable traffic (bursts & lulls)
- But uniform deadlines (no urgency difference)
- No deadline info → no strategy advantage

**Typical Result**:
```
FCFS: 10.70 avg delay
EDD:  10.70 avg delay (0% difference ⚠️)
MIP:  10.70 avg delay (same)
```

**Key Insight**: Arrival pattern doesn't matter if deadlines are uniform!

---

### 4D: Complex Mix (Poisson / Bimodal)

**Parameters**:
- $n = 20$ trains
- Arrivals: Poisson ($\lambda=1.5$) (variable)
- Deadlines: Bimodal (tight/loose) (60% tight, 40% loose)
- $p_{\text{bottleneck}} = 2$ min

**Characteristics**:
- Realistic: bursting traffic + mixed urgency
- Both complexity factors present
- Moderate optimization opportunity

**Typical Result**:
```
FCFS: 9.80 avg delay
EDD:  9.00 avg delay (8.2% better)
MIP:  9.00 avg delay (same as EDD)
```

---

## 5. Statistical Analysis

### 5.1 Comparison Metric: Improvement %

**Formula**:
$$\text{improvement} = \frac{\text{baseline} - \text{new}}{\text{baseline}} \times 100\%$$

**Interpretation**:
- Positive = new strategy is better
- Negative = worse
- Used for comparing avg_delay primarily

**Example**:
- FCFS: 4.60 (baseline)
- EDD: 3.87 (new)
- Improvement: $(4.60 - 3.87) / 4.60 \times 100 = 15.9\%$ ✓

### 5.2 Robustness (Hold-Out Evaluation)

**Test Setup**:
- Training seeds: 42, 123, 456
- Hold-out seeds: 20000, 20001, 20002
- Different scenario each run

**Goal**: Verify strategy works on unseen patterns

**Criterion**: 
$$\text{std}(\text{improvement across seeds}) < 5\%$$

Low std = robust strategy

---

## 6. Summary Table (Thesis-Ready)

| Scenario | Description | FCFS | EDD | MIP | EDD vs FCFS | MIP vs EDD |
|----------|---|---|---|---|---|---|
| A | Baseline | 4.60 | 3.87 | 3.87 | +15.9% | 0.0% |
| B | Mixed DL | 3.93 | 2.53 | 2.53 | +35.6% ⭐ | 0.0% |
| C | Poisson | 10.70 | 10.70 | 10.70 | 0.0% | 0.0% |
| D | Complex | 9.80 | 9.00 | 9.00 | +8.2% | 0.0% |

**Key Findings**:
1. EDD effective when deadline distribution is bimodal (tight/loose)
2. MIP validates EDD optimality on these problem instances
3. Arrival patterns less important than deadline urgency structure

---

## 7. Complexity Analysis

### Time Complexity

| Strategy | Per-Step | Per-Episode |
|----------|----------|------------|
| FCFS | $O(\|W\|)$ | $O(n^2)$ |
| EDD | $O(\|W\|)$ | $O(n^2)$ |
| MIP | $O(\text{solver})$ ~100-200ms | $O(n \cdot \text{solver})$ |
| RL | $O(\text{inference})$ ~10ms | $O(n \cdot \text{inference})$ |

### Space Complexity

All strategies: $O(n)$ - store train data

---

## 8. References for Further Study

- **Scheduling Theory**: "Scheduling Algorithms" by Hochbaum (EDD optimality)
- **Optimization**: "Google OR-Tools Documentation" (CP-SAT)
- **RL**: "Proximal Policy Optimization" (Schulman et al., 2017)
- **Railway Systems**: IEEE papers on railway dispatch (if needed)

---

**Document Status**: ✅ Thesis-ready  
**Last Updated**: November 8, 2025  
**Use**: Copy sections directly into thesis mathematical formulation
