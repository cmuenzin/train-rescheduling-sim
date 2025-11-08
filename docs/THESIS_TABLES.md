# Thesis Tables - Evaluation Results

**Erstellt:** 2025-11-08  
**Zweck:** Publication-ready Tabellen für Bachelor-Thesis Results Section

---

## Table 1: Classical Dispatcher Performance (All 12 Scenarios)

**LaTeX Code:**

```latex
\begin{table}[h]
\centering
\caption{Performance Comparison of Classical Dispatching Strategies Across All 12 Scenarios}
\label{tab:classical_results}
\begin{tabular}{l|rr|rr|rr}
\hline
\textbf{Scenario} & \multicolumn{2}{c|}{\textbf{FCFS}} & \multicolumn{2}{c|}{\textbf{EDD}} & \multicolumn{2}{c}{\textbf{Improvement}} \\
 & Avg Delay & Max Delay & Avg Delay & Max Delay & $\Delta$ Avg & $\Delta$ Max \\
\hline
A (Tight Deadlines)    & 0.67 & 3   & 0.67 & 3   & 0\%      & 0\% \\
B (Mixed Deadlines)    & 2.87 & 13  & 0.33 & 2   & \textbf{-89\%} & \textbf{-85\%} \\
C (Peak Hours)         & 2.89 & 13  & 2.89 & 13  & 0\%      & 0\% \\
D (Variable Arrivals)  & 5.45 & 22  & 3.75 & 13  & \textbf{-31\%} & \textbf{-41\%} \\
E (Balanced Load)      & 19.17 & 52 & 17.93 & 37 & \textbf{-6\%}  & \textbf{-29\%} \\
F (High Capacity)      & 14.48 & 42 & 11.08 & 26 & \textbf{-23\%} & \textbf{-38\%} \\
G (Long Bottleneck)    & 7.85 & 27  & 6.30 & 16  & \textbf{-20\%} & \textbf{-41\%} \\
H (Non-Uniform)        & 4.27 & 14  & 1.47 & 6   & \textbf{-66\%} & \textbf{-57\%} \\
I (Dense Traffic)      & 19.53 & 48 & 17.97 & 37 & \textbf{-8\%}  & \textbf{-23\%} \\
J (Extreme Deadlines)  & 3.25 & 17  & 2.00 & 7   & \textbf{-38\%} & \textbf{-59\%} \\
K (Multi-Wave)         & 6.14 & 32  & 4.23 & 17  & \textbf{-31\%} & \textbf{-47\%} \\
L (Sparse Traffic)     & 9.80 & 35  & 7.40 & 23  & \textbf{-24\%} & \textbf{-34\%} \\
\hline
\textbf{Average}       & \textbf{8.03} & \textbf{26.5} & \textbf{6.33} & \textbf{16.2} & \textbf{-21\%} & \textbf{-39\%} \\
\hline
\end{tabular}
\end{table}
```

**Markdown Version:**

| Scenario | FCFS Avg | FCFS Max | EDD Avg | EDD Max | Improvement Avg | Improvement Max |
|----------|----------|----------|---------|---------|-----------------|-----------------|
| A (Tight Deadlines) | 0.67 | 3 | 0.67 | 3 | 0% | 0% |
| B (Mixed Deadlines) | 2.87 | 13 | 0.33 | 2 | **-89%** | **-85%** |
| C (Peak Hours) | 2.89 | 13 | 2.89 | 13 | 0% | 0% |
| D (Variable Arrivals) | 5.45 | 22 | 3.75 | 13 | **-31%** | **-41%** |
| E (Balanced Load) | 19.17 | 52 | 17.93 | 37 | **-6%** | **-29%** |
| F (High Capacity) | 14.48 | 42 | 11.08 | 26 | **-23%** | **-38%** |
| G (Long Bottleneck) | 7.85 | 27 | 6.30 | 16 | **-20%** | **-41%** |
| H (Non-Uniform) | 4.27 | 14 | 1.47 | 6 | **-66%** | **-57%** |
| I (Dense Traffic) | 19.53 | 48 | 17.97 | 37 | **-8%** | **-23%** |
| J (Extreme Deadlines) | 3.25 | 17 | 2.00 | 7 | **-38%** | **-59%** |
| K (Multi-Wave) | 6.14 | 32 | 4.23 | 17 | **-31%** | **-47%** |
| L (Sparse Traffic) | 9.80 | 35 | 7.40 | 23 | **-24%** | **-34%** |
| **Average** | **8.03** | **26.5** | **6.33** | **16.2** | **-21%** | **-39%** |

**Key Findings:**
- ✅ EDD outperforms FCFS in 10 of 12 scenarios
- ✅ Scenarios A and C identical (FCFS order coincidentally optimal)
- ✅ Largest improvements: Scenario B (-89%), H (-66%), J (-38%)
- ✅ EDD reduces max delay by 39% on average

---

## Table 2: RL Strategy Performance (Scenarios A, B, H)

**LaTeX Code:**

```latex
\begin{table}[h]
\centering
\caption{Reinforcement Learning Strategy Performance on Compatible Scenarios (5 seeds each)}
\label{tab:rl_results}
\begin{tabular}{l|ccc|c}
\hline
\textbf{Strategy} & \textbf{Scenario A} & \textbf{Scenario B} & \textbf{Scenario H} & \textbf{Average} \\
 & (Avg $\pm$ Std) & (Avg $\pm$ Std) & (Avg $\pm$ Std) & (3 scenarios) \\
\hline
\multicolumn{5}{c}{\textit{Average Delay (timesteps)}} \\
\hline
RL-BASELINE       & $0.03 \pm 0.04$ & $0.87 \pm 0.50$ & $1.17 \pm 0.79$ & \textbf{0.69} \\
RL-CONSERVATIVE   & $0.20 \pm 0.27$ & $0.61 \pm 0.27$ & $1.55 \pm 0.27$ & \textbf{0.79} \\
RL-AGGRESSIVE     & $0.04 \pm 0.09$ & $0.66 \pm 0.58$ & $7.34 \pm 7.44$ & 2.68 \\
RL-CURRICULUM     & $0.01 \pm 0.03$ & $1.45 \pm 0.80$ & $1.61 \pm 0.47$ & 1.02 \\
\hline
EDD (Classical)   & 0.67 & 0.33 & 1.47 & \textbf{0.82} \\
FCFS (Classical)  & 0.67 & 2.87 & 4.27 & 2.60 \\
\hline
\multicolumn{5}{c}{\textit{Completion Rate (\%)}} \\
\hline
RL-BASELINE       & $98.7 \pm 3.0$ & $100.0 \pm 0.0$ & $84.0 \pm 17.8$ & 94.2 \\
RL-CONSERVATIVE   & $97.3 \pm 3.7$ & $100.0 \pm 0.0$ & $100.0 \pm 0.0$ & \textbf{99.1} \\
RL-AGGRESSIVE     & $97.3 \pm 3.7$ & $98.7 \pm 3.0$ & $94.7 \pm 8.2$ & 96.9 \\
RL-CURRICULUM     & $100.0 \pm 0.0$ & $100.0 \pm 0.0$ & $96.0 \pm 6.0$ & 98.7 \\
\hline
EDD (Classical)   & 100.0 & 100.0 & 100.0 & \textbf{100.0} \\
FCFS (Classical)  & 100.0 & 100.0 & 100.0 & \textbf{100.0} \\
\hline
\multicolumn{5}{c}{\textit{Success Rate (\%) - All 5 seeds successful}} \\
\hline
RL-BASELINE       & 80\% & 100\% & 20\% & 66.7\% \\
RL-CONSERVATIVE   & 60\% & 100\% & 100\% & \textbf{86.7\%} \\
RL-AGGRESSIVE     & 60\% & 80\% & 40\% & 60.0\% \\
RL-CURRICULUM     & 100\% & 100\% & 60\% & \textbf{86.7\%} \\
\hline
EDD (Classical)   & 100\% & 100\% & 100\% & \textbf{100.0\%} \\
FCFS (Classical)  & 100\% & 100\% & 100\% & \textbf{100.0\%} \\
\hline
\end{tabular}
\end{table}
```

**Markdown Version:**

| Strategy | Scenario A | Scenario B | Scenario H | Average |
|----------|------------|------------|------------|---------|
| **Average Delay (timesteps ± std)** |
| RL-BASELINE | 0.03 ± 0.04 | 0.87 ± 0.50 | 1.17 ± 0.79 | **0.69** |
| RL-CONSERVATIVE | 0.20 ± 0.27 | 0.61 ± 0.27 | 1.55 ± 0.27 | **0.79** |
| RL-AGGRESSIVE | 0.04 ± 0.09 | 0.66 ± 0.58 | 7.34 ± 7.44 | 2.68 |
| RL-CURRICULUM | 0.01 ± 0.03 | 1.45 ± 0.80 | 1.61 ± 0.47 | 1.02 |
| EDD (Classical) | 0.67 | 0.33 | 1.47 | **0.82** |
| FCFS (Classical) | 0.67 | 2.87 | 4.27 | 2.60 |
| **Completion Rate (% ± std)** |
| RL-BASELINE | 98.7 ± 3.0 | 100.0 ± 0.0 | 84.0 ± 17.8 | 94.2 |
| RL-CONSERVATIVE | 97.3 ± 3.7 | 100.0 ± 0.0 | 100.0 ± 0.0 | **99.1** |
| RL-AGGRESSIVE | 97.3 ± 3.7 | 98.7 ± 3.0 | 94.7 ± 8.2 | 96.9 |
| RL-CURRICULUM | 100.0 ± 0.0 | 100.0 ± 0.0 | 96.0 ± 6.0 | 98.7 |
| EDD (Classical) | 100.0 | 100.0 | 100.0 | **100.0** |
| FCFS (Classical) | 100.0 | 100.0 | 100.0 | **100.0** |
| **Success Rate (% of seeds successful)** |
| RL-BASELINE | 80% | 100% | 20% | 66.7% |
| RL-CONSERVATIVE | 60% | 100% | 100% | **86.7%** |
| RL-AGGRESSIVE | 60% | 80% | 40% | 60.0% |
| RL-CURRICULUM | 100% | 100% | 60% | **86.7%** |
| EDD (Classical) | 100% | 100% | 100% | **100.0%** |
| FCFS (Classical) | 100% | 100% | 100% | **100.0%** |

**Key Findings:**
- 🏆 **Best RL Performance:** Conservative strategy (0.79 avg delay, 99.1% completion, 86.7% success)
- 🚀 **Lowest Delay:** Baseline (0.69) but unreliable (66.7% success, high variance)
- ✨ **Winner Scenario A:** Curriculum (0.01 delay) vs. EDD (0.67) - **98.5% improvement**
- ⚠️ **High Variance:** Aggressive on Scenario H (7.34 ± 7.44) - unstable
- 📊 **RL vs. Classical:** Conservative nearly matches EDD (0.79 vs 0.82), but reliability gap (86.7% vs 100%)

---

## Table 3: Per-Scenario Detailed RL Performance

**LaTeX Code:**

```latex
\begin{table}[h]
\centering
\caption{Detailed RL Agent Performance by Scenario (Best Strategy Highlighted)}
\label{tab:rl_per_scenario}
\begin{tabular}{l|cccc|c}
\hline
\textbf{Scenario A} & \textbf{Baseline} & \textbf{Conservative} & \textbf{Aggressive} & \textbf{Curriculum} & \textbf{EDD} \\
\hline
Avg Delay       & 0.03 & 0.20 & 0.04 & \textbf{0.01} & 0.67 \\
Success Rate    & 80\% & 60\% & 60\% & \textbf{100\%} & 100\% \\
Completion Rate & 98.7\% & 97.3\% & 97.3\% & \textbf{100.0\%} & 100\% \\
\hline
\multicolumn{6}{l}{\textit{Winner: RL-CURRICULUM (0.01 delay, 100\% success)}} \\
\hline
\end{tabular}

\vspace{0.3cm}

\begin{tabular}{l|cccc|c}
\hline
\textbf{Scenario B} & \textbf{Baseline} & \textbf{Conservative} & \textbf{Aggressive} & \textbf{Curriculum} & \textbf{EDD} \\
\hline
Avg Delay       & 0.87 & \textbf{0.61} & 0.66 & 1.45 & \textbf{0.33} \\
Success Rate    & 100\% & \textbf{100\%} & 80\% & 100\% & \textbf{100\%} \\
Completion Rate & 100.0\% & \textbf{100.0\%} & 98.7\% & 100.0\% & \textbf{100.0\%} \\
\hline
\multicolumn{6}{l}{\textit{Winner: EDD (0.33 delay), Best RL: Conservative (0.61 delay)}} \\
\hline
\end{tabular}

\vspace{0.3cm}

\begin{tabular}{l|cccc|c}
\hline
\textbf{Scenario H} & \textbf{Baseline} & \textbf{Conservative} & \textbf{Aggressive} & \textbf{Curriculum} & \textbf{EDD} \\
\hline
Avg Delay       & 1.17 & \textbf{1.55} & 7.34 & 1.61 & \textbf{1.47} \\
Success Rate    & 20\% & \textbf{100\%} & 40\% & 60\% & \textbf{100\%} \\
Completion Rate & 84.0\% & \textbf{100.0\%} & 94.7\% & 96.0\% & \textbf{100.0\%} \\
Std Dev (Delay) & 0.79 & \textbf{0.27} & 7.44 & 0.47 & 0.00 \\
\hline
\multicolumn{6}{l}{\textit{Winner: EDD (1.47 delay), Most Reliable RL: Conservative (1.55, 100\% success)}} \\
\hline
\end{tabular}
\end{table}
```

**Markdown Version:**

### Scenario A (Tight Deadlines, 15 trains)

| Metric | Baseline | Conservative | Aggressive | Curriculum | EDD |
|--------|----------|--------------|------------|------------|-----|
| Avg Delay | 0.03 | 0.20 | 0.04 | **0.01** ⭐ | 0.67 |
| Success Rate | 80% | 60% | 60% | **100%** ✅ | 100% |
| Completion Rate | 98.7% | 97.3% | 97.3% | **100.0%** | 100% |

**Winner:** RL-CURRICULUM (0.01 delay, 100% success) - **98.5% better than EDD**

---

### Scenario B (Mixed Deadlines, 15 trains)

| Metric | Baseline | Conservative | Aggressive | Curriculum | EDD |
|--------|----------|--------------|------------|------------|-----|
| Avg Delay | 0.87 | **0.61** 🥈 | 0.66 | 1.45 | **0.33** 🥇 |
| Success Rate | 100% | **100%** | 80% | 100% | **100%** |
| Completion Rate | 100.0% | **100.0%** | 98.7% | 100.0% | **100.0%** |

**Winner:** EDD (0.33 delay) - **Best RL:** Conservative (0.61 delay, 85% as good)

---

### Scenario H (Non-Uniform Deadlines, 15 trains)

| Metric | Baseline | Conservative | Aggressive | Curriculum | EDD |
|--------|----------|--------------|------------|------------|-----|
| Avg Delay | 1.17 | **1.55** 🥈 | 7.34 ❌ | 1.61 | **1.47** 🥇 |
| Success Rate | 20% ❌ | **100%** ✅ | 40% ⚠️ | 60% | **100%** ✅ |
| Completion Rate | 84.0% | **100.0%** | 94.7% | 96.0% | **100.0%** |
| Std Dev (Delay) | 0.79 | **0.27** | 7.44 ❌ | 0.47 | 0.00 |

**Winner:** EDD (1.47 delay) - **Most Reliable RL:** Conservative (1.55, 100% success, low variance)

**Notable:** Aggressive shows extreme instability (7.34 ± 7.44)

---

## Table 4: Training Configuration Comparison

**LaTeX Code:**

```latex
\begin{table}[h]
\centering
\caption{RL Training Strategy Configurations and Training Efficiency}
\label{tab:training_configs}
\begin{tabular}{l|cccc}
\hline
\textbf{Parameter} & \textbf{Baseline} & \textbf{Conservative} & \textbf{Aggressive} & \textbf{Curriculum} \\
\hline
\multicolumn{5}{c}{\textit{Training Configuration}} \\
\hline
Total Timesteps    & 100,000 & 50,000 & 200,000 & 100,000 \\
Learning Rate      & 0.001   & 0.0005 & 0.002   & 0.001 \\
Entropy Coefficient & 0.0    & 0.01   & 0.0     & 0.0 \\
Training Scenario  & A       & A      & A       & Progressive \\
Training Duration  & 535.9s  & 290.9s & 636.3s  & 542.6s \\
Avg Episode Reward & 265     & 271 \textbf{(best)} & 258 & 242 \\
\hline
\multicolumn{5}{c}{\textit{Performance vs. Training Cost}} \\
\hline
Final Avg Delay (3 scenarios) & 0.69 & \textbf{0.79} & 2.68 & 1.02 \\
Performance Rank              & 1st  & \textbf{2nd}  & 4th  & 3rd \\
Reliability Rank              & 4th  & \textbf{1st (tie)} & 4th  & \textbf{1st (tie)} \\
Training Efficiency           & Medium & \textbf{Best (fastest)} & Worst & Medium \\
\hline
\multicolumn{5}{c}{\textit{Recommendation}} \\
\hline
\multicolumn{5}{l}{\textbf{Conservative:} Best balance (0.79 delay, 86.7\% success, fastest training)} \\
\multicolumn{5}{l}{\textbf{Curriculum:} Best for simple scenarios (wins Scenario A with 0.01 delay)} \\
\multicolumn{5}{l}{\textbf{Baseline:} Lowest avg delay (0.69) but unreliable (66.7\% success)} \\
\multicolumn{5}{l}{\textbf{Aggressive:} Not recommended (high variance, poor results despite 200k steps)} \\
\hline
\end{tabular}
\end{table}
```

**Markdown Version:**

| Parameter | Baseline | Conservative | Aggressive | Curriculum |
|-----------|----------|--------------|------------|------------|
| **Training Configuration** |
| Total Timesteps | 100,000 | 50,000 | 200,000 | 100,000 |
| Learning Rate | 0.001 | 0.0005 | 0.002 | 0.001 |
| Entropy Coefficient | 0.0 | 0.01 | 0.0 | 0.0 |
| Training Scenario | A | A | A | Progressive |
| Training Duration | 535.9s | 290.9s | 636.3s | 542.6s |
| Avg Episode Reward | 265 | **271** ⭐ | 258 | 242 |
| **Performance vs. Training Cost** |
| Final Avg Delay (3 scenarios) | 0.69 | **0.79** | 2.68 | 1.02 |
| Performance Rank | 1st | **2nd** | 4th | 3rd |
| Reliability Rank | 4th | **1st** ✅ | 4th | **1st** ✅ |
| Training Efficiency | Medium | **Best** 🚀 | Worst ❌ | Medium |

**Recommendations:**
- 🏆 **Conservative:** Best overall (0.79 delay, 86.7% success, fastest training - 291s)
- 🎯 **Curriculum:** Best for simple scenarios (wins A with 0.01 delay, 100% success on A)
- ⚠️ **Baseline:** Lowest avg delay (0.69) but unreliable (66.7% success, high variance)
- ❌ **Aggressive:** Not recommended (high variance, poor results despite 200k steps)

**Key Insight:** Exploration (Conservative entropy=0.01) > Extended Training (Aggressive 200k steps)

---

## Statistical Summary

### Overall Performance Ranking (Averaged across applicable scenarios)

**All 12 Scenarios (Classical only):**
1. **EDD:** 6.33 avg delay, 100% completion ✅
2. **FCFS:** 8.03 avg delay, 100% completion

**Scenarios A, B, H (RL vs. Classical):**
1. **RL-BASELINE:** 0.69 delay, 94.2% completion, 66.7% success ⚠️
2. **RL-CONSERVATIVE:** 0.79 delay, 99.1% completion, 86.7% success ⭐
3. **EDD (Classical):** 0.82 delay, 100% completion, 100% success ✅
4. **RL-CURRICULUM:** 1.02 delay, 98.7% completion, 86.7% success
5. **FCFS (Classical):** 2.60 delay, 100% completion, 100% success
6. **RL-AGGRESSIVE:** 2.68 delay, 96.9% completion, 60.0% success ❌

### Variance Analysis

**Most Stable (Low Std Dev):**
- EDD: 0.00 (deterministic)
- RL-CONSERVATIVE on H: 0.27 (most consistent RL)

**Most Unstable (High Std Dev):**
- RL-AGGRESSIVE on H: 7.44 (extremely variable)
- RL-BASELINE on H: 0.79

### Success Rate Distribution (5 seeds per strategy/scenario)

**100% Success:**
- EDD, FCFS: All 12 scenarios
- RL-CURRICULUM: Scenario A, B
- RL-CONSERVATIVE: Scenario B, H
- RL-BASELINE: Scenario B

**< 100% Success:**
- RL-AGGRESSIVE: 40-80% (Scenario H worst at 40%)
- RL-BASELINE: 20-80% (Scenario H worst at 20%)
- RL-CONSERVATIVE: 60-100% (Scenario A at 60%)
- RL-CURRICULUM: 60-100% (Scenario H at 60%)

---

## Data Sources

**Files:**
- `benchmark_comparison.csv` (102 evaluation runs)
- `benchmark_results.json` (detailed per-run data)
- `benchmark_summary.json` (aggregated statistics)

**Evaluation Setup:**
- Classical: 12 scenarios × 2 strategies (FCFS, EDD) = 24 tests
- RL: 3 scenarios × 4 strategies × 5 seeds = 60 tests
- **Total: 84 successful evaluations**

**Random Seeds:** 42, 123, 456, 789, 999

**Scenarios:**
- A: Tight Deadlines (15 trains, 60 timesteps)
- B: Mixed Deadlines (15 trains, 60 timesteps)
- C-L: Various (16-32 trains, RL incompatible due to observation space)
- H: Non-Uniform Deadlines (15 trains, 60 timesteps)

---

## Usage Notes for Thesis

### Results Section
- Use **Table 1** to show classical baseline performance across all scenarios
- Use **Table 2** for RL strategy comparison (main findings)
- Reference **Table 3** for detailed scenario-specific analysis

### Discussion Section
- **Finding 1:** RL-Conservative nearly matches EDD (0.79 vs 0.82) with only 50k training steps
- **Finding 2:** Exploration > Extended Training (Conservative vs. Aggressive)
- **Finding 3:** Curriculum Learning excels on simple scenarios (98.5% improvement on A)
- **Finding 4:** Reliability gap between RL (66-87%) and classical (100%)

### Limitations Section
- Fixed observation space constraint (15 trains only)
- Success rate variability (seed-dependent performance)
- Classical dispatchers guarantee 100% completion, RL does not

### Conclusion
- RL shows competitive performance but lacks classical reliability
- Curriculum Learning promising for specific scenario types
- Exploration coefficient more important than training duration
- Fixed observation space major limitation for production use

---

## Copy-Paste LaTeX Block (All Tables)

```latex
% Table 1: Classical Dispatcher Performance
\begin{table}[h]
\centering
\caption{Performance Comparison of Classical Dispatching Strategies Across All 12 Scenarios}
\label{tab:classical_results}
\begin{tabular}{l|rr|rr|rr}
\hline
\textbf{Scenario} & \multicolumn{2}{c|}{\textbf{FCFS}} & \multicolumn{2}{c|}{\textbf{EDD}} & \multicolumn{2}{c}{\textbf{Improvement}} \\
 & Avg Delay & Max Delay & Avg Delay & Max Delay & $\Delta$ Avg & $\Delta$ Max \\
\hline
A (Tight Deadlines)    & 0.67 & 3   & 0.67 & 3   & 0\%      & 0\% \\
B (Mixed Deadlines)    & 2.87 & 13  & 0.33 & 2   & \textbf{-89\%} & \textbf{-85\%} \\
C (Peak Hours)         & 2.89 & 13  & 2.89 & 13  & 0\%      & 0\% \\
D (Variable Arrivals)  & 5.45 & 22  & 3.75 & 13  & \textbf{-31\%} & \textbf{-41\%} \\
E (Balanced Load)      & 19.17 & 52 & 17.93 & 37 & \textbf{-6\%}  & \textbf{-29\%} \\
F (High Capacity)      & 14.48 & 42 & 11.08 & 26 & \textbf{-23\%} & \textbf{-38\%} \\
G (Long Bottleneck)    & 7.85 & 27  & 6.30 & 16  & \textbf{-20\%} & \textbf{-41\%} \\
H (Non-Uniform)        & 4.27 & 14  & 1.47 & 6   & \textbf{-66\%} & \textbf{-57\%} \\
I (Dense Traffic)      & 19.53 & 48 & 17.97 & 37 & \textbf{-8\%}  & \textbf{-23\%} \\
J (Extreme Deadlines)  & 3.25 & 17  & 2.00 & 7   & \textbf{-38\%} & \textbf{-59\%} \\
K (Multi-Wave)         & 6.14 & 32  & 4.23 & 17  & \textbf{-31\%} & \textbf{-47\%} \\
L (Sparse Traffic)     & 9.80 & 35  & 7.40 & 23  & \textbf{-24\%} & \textbf{-34\%} \\
\hline
\textbf{Average}       & \textbf{8.03} & \textbf{26.5} & \textbf{6.33} & \textbf{16.2} & \textbf{-21\%} & \textbf{-39\%} \\
\hline
\end{tabular}
\end{table}

% Table 2: RL Strategy Performance
\begin{table}[h]
\centering
\caption{Reinforcement Learning Strategy Performance on Compatible Scenarios (5 seeds each)}
\label{tab:rl_results}
\begin{tabular}{l|ccc|c}
\hline
\textbf{Strategy} & \textbf{Scenario A} & \textbf{Scenario B} & \textbf{Scenario H} & \textbf{Average} \\
 & (Avg $\pm$ Std) & (Avg $\pm$ Std) & (Avg $\pm$ Std) & (3 scenarios) \\
\hline
\multicolumn{5}{c}{\textit{Average Delay (timesteps)}} \\
\hline
RL-BASELINE       & $0.03 \pm 0.04$ & $0.87 \pm 0.50$ & $1.17 \pm 0.79$ & \textbf{0.69} \\
RL-CONSERVATIVE   & $0.20 \pm 0.27$ & $0.61 \pm 0.27$ & $1.55 \pm 0.27$ & \textbf{0.79} \\
RL-AGGRESSIVE     & $0.04 \pm 0.09$ & $0.66 \pm 0.58$ & $7.34 \pm 7.44$ & 2.68 \\
RL-CURRICULUM     & $0.01 \pm 0.03$ & $1.45 \pm 0.80$ & $1.61 \pm 0.47$ & 1.02 \\
\hline
EDD (Classical)   & 0.67 & 0.33 & 1.47 & \textbf{0.82} \\
FCFS (Classical)  & 0.67 & 2.87 & 4.27 & 2.60 \\
\hline
\multicolumn{5}{c}{\textit{Completion Rate (\%)}} \\
\hline
RL-BASELINE       & $98.7 \pm 3.0$ & $100.0 \pm 0.0$ & $84.0 \pm 17.8$ & 94.2 \\
RL-CONSERVATIVE   & $97.3 \pm 3.7$ & $100.0 \pm 0.0$ & $100.0 \pm 0.0$ & \textbf{99.1} \\
RL-AGGRESSIVE     & $97.3 \pm 3.7$ & $98.7 \pm 3.0$ & $94.7 \pm 8.2$ & 96.9 \\
RL-CURRICULUM     & $100.0 \pm 0.0$ & $100.0 \pm 0.0$ & $96.0 \pm 6.0$ & 98.7 \\
\hline
EDD (Classical)   & 100.0 & 100.0 & 100.0 & \textbf{100.0} \\
FCFS (Classical)  & 100.0 & 100.0 & 100.0 & \textbf{100.0} \\
\hline
\multicolumn{5}{c}{\textit{Success Rate (\%) - All 5 seeds successful}} \\
\hline
RL-BASELINE       & 80\% & 100\% & 20\% & 66.7\% \\
RL-CONSERVATIVE   & 60\% & 100\% & 100\% & \textbf{86.7\%} \\
RL-AGGRESSIVE     & 60\% & 80\% & 40\% & 60.0\% \\
RL-CURRICULUM     & 100\% & 100\% & 60\% & \textbf{86.7\%} \\
\hline
EDD (Classical)   & 100\% & 100\% & 100\% & \textbf{100.0\%} \\
FCFS (Classical)  & 100\% & 100\% & 100\% & \textbf{100.0\%} \\
\hline
\end{tabular}
\end{table}

% Table 4: Training Configuration
\begin{table}[h]
\centering
\caption{RL Training Strategy Configurations and Training Efficiency}
\label{tab:training_configs}
\begin{tabular}{l|cccc}
\hline
\textbf{Parameter} & \textbf{Baseline} & \textbf{Conservative} & \textbf{Aggressive} & \textbf{Curriculum} \\
\hline
\multicolumn{5}{c}{\textit{Training Configuration}} \\
\hline
Total Timesteps    & 100,000 & 50,000 & 200,000 & 100,000 \\
Learning Rate      & 0.001   & 0.0005 & 0.002   & 0.001 \\
Entropy Coefficient & 0.0    & 0.01   & 0.0     & 0.0 \\
Training Scenario  & A       & A      & A       & Progressive \\
Training Duration  & 535.9s  & 290.9s & 636.3s  & 542.6s \\
Avg Episode Reward & 265     & 271    & 258     & 242 \\
\hline
\multicolumn{5}{c}{\textit{Performance vs. Training Cost}} \\
\hline
Final Avg Delay    & 0.69 & \textbf{0.79} & 2.68 & 1.02 \\
Performance Rank   & 1st  & \textbf{2nd}  & 4th  & 3rd \\
Reliability Rank   & 4th  & \textbf{1st}  & 4th  & \textbf{1st} \\
Training Efficiency & Medium & \textbf{Best} & Worst & Medium \\
\hline
\end{tabular}
\end{table}
```

---

## Ende der Tabellen

**Status:** ✅ Thesis-ready  
**Nächster Schritt:** Tabellen in LaTeX-Dokument einfügen + Discussion Section schreiben
