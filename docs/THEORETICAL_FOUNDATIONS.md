# Theoretische Grundlagen – Engstellen-Dispatching

**Zweck:** Theoretisches Fundament für die Methodologie der Bachelor-Thesis  
**Scope:** Allgemeine Konzepte und mathematische Formalisierung (ohne projektspezifische Implementation)

---

## 1. Dispatching-Probleme im Schienenverkehr

### 1.1 Definition und Einordnung

**Dispatching** bezeichnet die operative Steuerung von Zügen durch ein Verkehrsnetz, insbesondere die Entscheidung über Reihenfolge und Timing bei der Nutzung von Ressourcen mit begrenzter Kapazität (Engstellen).

**Engstellen** (Bottlenecks) sind Netzabschnitte, die nur von einem Zug gleichzeitig genutzt werden können, z.B.:
- Eingleisige Streckenabschnitte
- Brücken
- Tunnel
- Kreuzungsbereiche

**Problemstellung:**
Gegeben sei eine Menge von Zügen $T = \{1, 2, \ldots, n\}$, die eine Engstelle passieren müssen. Für jeden Zug $i \in T$ sind bekannt:
- **Ankunftszeit** $r_i$ (Release Time): Zeitpunkt, ab dem Zug bereit ist
- **Planslot** $d_i$ (Due Date): Geplanter Zeitpunkt der Engstellenpassage
- **Traversierungszeit** $p_i$ (Processing Time): Dauer der Engstellennutzung

**Ziel:** Bestimme eine Dispatching-Reihenfolge, die ein definiertes Optimierungskriterium (z.B. Gesamtverspätung) minimiert, unter Einhaltung der Kapazitätsbeschränkungen.

---

### 1.2 Formale Modellierung als Scheduling-Problem

Das Engstellen-Dispatching lässt sich als **Single-Machine Scheduling Problem** mit Release Dates formalisieren:

**Notation (nach Graham et al., 1979):**
$$1 \mid r_i \mid \sum w_i C_i$$

- **$1$:** Einzelne Maschine (Engstelle)
- **$r_i$:** Release Dates (Ankünfte nicht gleichzeitig)
- **$\sum w_i C_i$:** Zielfunktion (gewichtete Completion Times)

**Entscheidungsvariablen:**
- $x_{it} \in \{0,1\}$: Binärvariable, 1 gdw. Zug $i$ zum Zeitpunkt $t$ die Engstelle betritt
- $C_i$: Completion Time von Zug $i$ (Zeitpunkt, zu dem Engstelle verlassen wird)
- $L_i = C_i - d_i$: Lateness (kann negativ sein bei früher Ankunft)
- $T_i = \max(0, L_i)$: Tardiness (nur positive Verspätung)

**Nebenbedingungen:**
1. **Kapazitätsbeschränkung:** Zu jedem Zeitpunkt höchstens ein Zug in Engstelle
   $$\sum_{i \in T} x_{it} \leq 1 \quad \forall t$$

2. **Release Time Constraint:** Zug kann frühestens ab $r_i$ starten
   $$\sum_{t < r_i} x_{it} = 0 \quad \forall i$$

3. **Non-Preemption:** Einmal gestartet, muss Zug komplett passieren
   $$\sum_{t=s}^{s+p_i-1} x_{it} = p_i \quad \text{wenn Zug } i \text{ bei } s \text{ startet}$$

---

### 1.3 Komplexitätstheoretische Einordnung

**Theorem (Lenstra et al., 1977):**  
Das Problem $1 \mid r_i \mid \sum w_i C_i$ ist **NP-hard** in the strong sense.

**Implikationen:**
- Keine polynomialen Algorithmen bekannt für optimale Lösung
- Exakte Verfahren (Branch-and-Bound, MIP) haben exponentielle Worst-Case-Laufzeit
- Heuristische Verfahren notwendig für große Instanzen ($n > 100$)

**Spezialfälle mit polynomialen Algorithmen:**
1. **$1 \mid\mid \sum C_i$** (ohne Release Dates): Shortest Processing Time (SPT) optimal in $O(n \log n)$
2. **$1 \mid r_i \mid L_{\max}$** (Maximum Lateness): Earliest Due Date (EDD) mit Preemption in $O(n \log n)$

**Relevanz für Thesis:**  
Da unser Problem $n \in [15, 32]$ Züge umfasst (kleine bis mittlere Instanzen), sind sowohl exakte Verfahren (MIP) als auch Heuristiken (Greedy, RL) praktikabel und vergleichbar.

---

## 2. Greedy-Heuristiken

### 2.1 First-Come-First-Served (FCFS)

**Prinzip:** Dispatche Züge in Reihenfolge ihrer Ankunftszeit $r_i$.

**Algorithmus:**
```
Sortiere T nach r_i aufsteigend
Für jeden Zug i in sortierter Reihenfolge:
    Starte Zug i zum frühestmöglichen Zeitpunkt t ≥ max(r_i, C_{i-1})
    Setze C_i = t + p_i
```

**Eigenschaften:**
- **Laufzeit:** $O(n \log n)$ (durch Sortierung)
- **Fairness:** Garantiert, dass früher ankommende Züge nicht überholt werden
- **Optimalität:** Nicht optimal für $\sum T_i$ (Total Tardiness)
- **Praktische Anwendung:** Standard in vielen Leitsystemen ohne Optimierung

**Approximationsgüte:**
- Keine konstante Approximationsgarantie für $\sum T_i$
- Worst-Case Ratio kann beliebig groß werden (Beispiel: $n$ Züge mit $r_1 = 0, d_1 = M$ und $r_2 = \ldots = r_n = 1, d_2 = \ldots = d_n = 2$ bei $M \gg 1$)

---

### 2.2 Earliest Due Date (EDD)

**Prinzip:** Dispatche Züge in Reihenfolge ihrer Planslots $d_i$ (Deadlines).

**Algorithmus:**
```
Für jeden Zeitpunkt t:
    W = {i ∈ T : r_i ≤ t und Zug i wartet}  // Wartende Züge
    Wenn W ≠ ∅ und Engstelle frei:
        Wähle i* = argmin{d_i : i ∈ W}
        Dispatche Zug i*
```

**Eigenschaften:**
- **Laufzeit:** $O(n \log n)$ mit Priority Queue
- **Optimalität:** Optimal für $L_{\max}$ (Maximum Lateness) **ohne** Release Dates
- **Mit Release Dates:** Nicht optimal, aber oft gute Approximation
- **Praktische Anwendung:** Weit verbreitet in Scheduling-Systemen

**Theorem (Jackson, 1955):**  
EDD ist optimal für $1 \mid\mid L_{\max}$ (ohne Release Dates).

**Mit Release Dates ($1 \mid r_i \mid L_{\max}$):**  
EDD nicht optimal, aber oft in der Praxis gut. Optimale Lösung erfordert Branch-and-Bound (Carlier, 1982).

**Für Total Tardiness ($\sum T_i$):**  
EDD ist Heuristik ohne Optimalitätsgarantie, aber empirisch oft besser als FCFS.

---

### 2.3 Weitere Greedy-Varianten (Überblick)

**Shortest Processing Time (SPT):**
- Dispatche Zug mit kürzester Traversierungszeit $p_i$
- Optimal für $1 \mid\mid \sum C_i$ (ohne Release Dates)
- Für unser Problem meist nicht sinnvoll (alle $p_i$ ähnlich)

**Weighted Shortest Processing Time (WSPT):**
- Dispatche nach $\frac{w_i}{p_i}$ (Smith's Rule, 1956)
- Optimal für $1 \mid\mid \sum w_i C_i$

**Modified Due Date (MDD):**
- Dispatche nach $\max(d_i, C_{current} + p_i)$
- Berücksichtigt aktuelle Zeit dynamisch

---

## 3. Optimierungsbasierte Verfahren (Mixed-Integer Programming)

### 3.1 MIP-Formulierung für Engstellen-Dispatching

**Grundidee:** Formuliere Scheduling-Problem als gemischt-ganzzahliges Optimierungsproblem (MIP) und löse mit Standard-Solvern (CPLEX, Gurobi, OR-Tools).

**Entscheidungsvariablen:**
- $x_{it} \in \{0,1\}$: Zug $i$ startet zum Zeitpunkt $t$
- $C_i \in \mathbb{Z}_{\geq 0}$: Completion Time von Zug $i$
- $T_i \in \mathbb{Z}_{\geq 0}$: Tardiness von Zug $i$

**Zielfunktion (Total Tardiness):**
$$\min \sum_{i=1}^{n} T_i$$

**Nebenbedingungen:**

1. **Jeder Zug startet genau einmal:**
   $$\sum_{t=0}^{H} x_{it} = 1 \quad \forall i \in T$$
   (wobei $H$ = Zeithorizont)

2. **Release Time Constraint:**
   $$\sum_{t=0}^{r_i - 1} x_{it} = 0 \quad \forall i \in T$$

3. **Kapazitätsbeschränkung (keine Überlappung):**
   $$\sum_{i=1}^{n} \sum_{s=\max(0, t-p_i+1)}^{t} x_{is} \leq 1 \quad \forall t \in [0, H]$$
   
   Alternative kompakte Formulierung mit Big-M:
   $$C_i - C_j \geq p_j - M(1 - y_{ij}) \quad \forall i \neq j$$
   $$C_j - C_i \geq p_i - M \cdot y_{ij} \quad \forall i \neq j$$
   wobei $y_{ij} \in \{0,1\}$ angibt, ob Zug $i$ vor Zug $j$ dispatcht wird.

4. **Completion Time Definition:**
   $$C_i = \sum_{t=0}^{H} t \cdot x_{it} + p_i \quad \forall i \in T$$

5. **Tardiness Definition:**
   $$T_i \geq C_i - d_i \quad \forall i \in T$$
   $$T_i \geq 0 \quad \forall i \in T$$

**Modellgröße:**
- Variablen: $O(n \cdot H)$ binäre + $O(n)$ kontinuierliche
- Constraints: $O(n \cdot H)$
- Für $n = 30, H = 100$: ca. 3000 binäre Variablen

---

### 3.2 Receding Horizon Optimization

**Problem:** MIP-Lösung für gesamten Zeithorizont $H$ kann bei großen Instanzen zu lange dauern.

**Lösung: Receding Horizon (Model Predictive Control)**

**Algorithmus:**
```
Für jeden Zeitschritt t:
    1. Bestimme Menge wartender Züge W(t)
    2. Wähle Lookahead-Fenster: W_k(t) = erste k Züge aus W(t)
    3. Formuliere MIP für W_k(t) über Horizont [t, t + Δt]
    4. Löse MIP → erhalte optimale Dispatching-Sequenz σ*
    5. Führe erste Aktion aus σ* aus
    6. Verwerfe restliche Lösung, inkrementiere t
```

**Parameter:**
- $k$: Lookahead-Größe (z.B. $k = 5$)
- $\Delta t$: Zeithorizont (z.B. $\Delta t = 20$)

**Eigenschaften:**
- **Laufzeit:** $O(H \cdot \text{solve}(k, \Delta t))$, wobei solve() MIP-Lösung
- **Approximationsgüte:** Keine theoretische Garantie, aber empirisch oft nahe am Optimum
- **Online-Fähigkeit:** Kann mit dynamisch ankommenden Zügen umgehen
- **Praktische Anwendung:** Standard in Model Predictive Control (MPC)

**Theorem (informell):**  
Für $k \to n$ und $\Delta t \to H$ konvergiert Receding Horizon zur optimalen Lösung.

---

### 3.3 Solver und Laufzeitkomplexität

**Standard-Solver:**
- **CPLEX:** Kommerzielle Software (IBM), State-of-the-Art
- **Gurobi:** Kommerzielle Software, ähnlich CPLEX
- **HiGHS:** Open-Source, schnell für LP/MIP
- **OR-Tools:** Google Open-Source, verwendet HiGHS/SCIP Backend
- **SCIP:** Open-Source, akademischer Standard

**Laufzeitkomplexität:**
- **Theoretisch:** Exponentiell in $n$ (NP-hard)
- **Praktisch:** Moderne Solver lösen Instanzen mit $n \leq 50$ oft in Sekunden
- **Heuristiken:** Branch-and-Bound mit Pruning, Cutting Planes

**Für unser Problem ($n \in [15, 32]$):**
- Volle MIP-Lösung: < 1 Sekunde (typisch)
- Receding Horizon mit $k=5$: < 0.1 Sekunden pro Dispatching-Entscheidung

---

## 4. Reinforcement Learning für Dispatching

### 4.1 Markov Decision Process (MDP) Formalisierung

**Definition:** Ein MDP ist ein Tupel $(S, A, P, R, \gamma)$:
- $S$: Zustandsraum (State Space)
- $A$: Aktionsraum (Action Space)
- $P: S \times A \times S \to [0,1]$: Übergangswahrscheinlichkeiten
- $R: S \times A \to \mathbb{R}$: Reward-Funktion
- $\gamma \in [0,1]$: Discount-Faktor

**Dispatching als MDP:**

**Zustand** $s_t \in S$ zum Zeitpunkt $t$:
$$s_t = (t, B_t, \{(r_i, d_i, \text{status}_i)\}_{i \in T})$$

wobei:
- $t$: Aktuelle Zeit
- $B_t$: Bottleneck-Status (frei/belegt, verbleibende Zeit)
- $r_i, d_i$: Release Time, Due Date von Zug $i$
- $\text{status}_i \in \{\text{NOT\_ARRIVED}, \text{WAITING}, \text{IN\_BOTTLENECK}, \text{DONE}\}$

**Aktion** $a_t \in A$:
$$a_t = \begin{cases}
i \in T & \text{dispatche Zug } i \\
\emptyset & \text{tue nichts (warte)}
\end{cases}$$

**Reward** $r_t = R(s_t, a_t)$:
$$r_t = \begin{cases}
10 - 0.5 \cdot T_i & \text{wenn Zug } i \text{ fertig} \\
0 & \text{sonst}
\end{cases}$$

(wobei $T_i = \max(0, C_i - d_i)$ die Tardiness von Zug $i$)

**Übergang** $s_{t+1} \sim P(\cdot \mid s_t, a_t)$:
- Deterministisch in unserem Fall (keine Stochastik)
- $s_{t+1}$ ergibt sich aus Simulationsschritt

**Ziel:** Finde Policy $\pi: S \to A$, die erwarteten kumulierten Reward maximiert:
$$\pi^* = \arg\max_\pi \mathbb{E}\left[\sum_{t=0}^{T} \gamma^t r_t \mid \pi\right]$$

---

### 4.2 Policy Gradient Methods (PPO)

**Grundidee:** Lerne parametrisierte Policy $\pi_\theta(a \mid s)$ direkt durch Gradientenaufstieg auf erwarteten Reward.

**Policy Parametrisierung:**
$$\pi_\theta(a \mid s) = \text{Softmax}(\text{NN}_\theta(s))$$

wobei $\text{NN}_\theta$ ein neuronales Netz mit Parametern $\theta$ ist.

**Policy Gradient Theorem (Williams, 1992):**
$$\nabla_\theta J(\theta) = \mathbb{E}_{\tau \sim \pi_\theta}\left[\sum_{t=0}^{T} \nabla_\theta \log \pi_\theta(a_t \mid s_t) \cdot G_t\right]$$

wobei:
- $\tau = (s_0, a_0, r_0, s_1, \ldots)$: Trajektorie
- $G_t = \sum_{k=t}^{T} \gamma^{k-t} r_k$: Discounted Return ab Zeitpunkt $t$

**Problem:** Hohe Varianz der Gradienten → langsame Konvergenz

---

### 4.3 Proximal Policy Optimization (PPO)

**Motivation:** Stabilere Updates durch Begrenzung der Policy-Änderung pro Update.

**PPO-Clip Objective (Schulman et al., 2017):**
$$L^{\text{CLIP}}(\theta) = \mathbb{E}_t\left[\min\left(r_t(\theta) \hat{A}_t, \text{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon) \hat{A}_t\right)\right]$$

wobei:
- $r_t(\theta) = \frac{\pi_\theta(a_t \mid s_t)}{\pi_{\theta_{\text{old}}}(a_t \mid s_t)}$: Importance Sampling Ratio
- $\hat{A}_t$: Advantage Estimate (siehe unten)
- $\epsilon$: Clip-Parameter (typisch $\epsilon = 0.2$)

**Intuition:**
- $r_t(\theta)$ misst, wie stark neue Policy $\pi_\theta$ von alter Policy $\pi_{\theta_{\text{old}}}$ abweicht
- Clipping verhindert zu große Updates: $r_t(\theta) \in [1-\epsilon, 1+\epsilon]$
- Für positive Advantage ($\hat{A}_t > 0$): Ermutige Aktion, aber nicht zu stark
- Für negative Advantage ($\hat{A}_t < 0$): Bestrafe Aktion, aber nicht zu stark

---

### 4.4 Advantage Estimation (GAE)

**Advantage Function:**
$$A^\pi(s, a) = Q^\pi(s, a) - V^\pi(s)$$

wobei:
- $Q^\pi(s, a) = \mathbb{E}_\pi[G_t \mid s_t = s, a_t = a]$: Action-Value
- $V^\pi(s) = \mathbb{E}_\pi[G_t \mid s_t = s]$: State-Value

**Interpretation:** Wie viel besser ist Aktion $a$ im Vergleich zur durchschnittlichen Aktion?

**Generalized Advantage Estimation (GAE, Schulman et al., 2016):**
$$\hat{A}_t^{\text{GAE}(\gamma, \lambda)} = \sum_{l=0}^{\infty} (\gamma \lambda)^l \delta_{t+l}$$

wobei:
- $\delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)$: TD-Error
- $\lambda \in [0,1]$: GAE-Parameter (typisch $\lambda = 0.95$)

**Trade-off:**
- $\lambda = 0$: Nur 1-Step TD (niedrige Varianz, hoher Bias)
- $\lambda = 1$: Monte-Carlo Return (hohe Varianz, kein Bias)
- $\lambda \in (0,1)$: Kompromiss

---

### 4.5 PPO-Algorithmus (vollständig)

**Hyperparameter:**
- $N$: Anzahl paralleler Environments
- $T$: Steps pro Rollout
- $K$: Anzahl Epochen für Update
- $M$: Minibatch-Größe
- $\alpha$: Learning Rate
- $\gamma$: Discount Factor
- $\lambda$: GAE-Parameter
- $\epsilon$: Clip-Parameter

**Algorithmus:**
```
Initialisiere Policy π_θ und Value Function V_φ (z.B. neuronale Netze)

Für jede Iteration i = 1, 2, ...:
    1. Rollout-Phase:
       Sammle N·T Transitions (s_t, a_t, r_t, s_{t+1}) 
       durch Ausführung von π_θ in N parallelen Environments
    
    2. Advantage Estimation:
       Berechne GAE-Advantages Â_t für alle Transitions
    
    3. Update-Phase (K Epochen):
       Für Epoche k = 1, ..., K:
           Shuffle Rollout-Data
           Für jeden Minibatch M:
               Berechne L^CLIP(θ) und L^VF(φ) (Value Function Loss)
               Update θ ← θ + α · ∇_θ L^CLIP(θ)
               Update φ ← φ + α · ∇_φ L^VF(φ)
```

**Value Function Loss:**
$$L^{\text{VF}}(\phi) = \mathbb{E}_t\left[(V_\phi(s_t) - G_t)^2\right]$$

**Combined Loss (oft verwendet):**
$$L^{\text{PPO}}(\theta, \phi) = L^{\text{CLIP}}(\theta) - c_1 L^{\text{VF}}(\phi) + c_2 S[\pi_\theta](s_t)$$

wobei:
- $c_1$: Value Function Koeffizient (typisch $c_1 = 0.5$)
- $c_2$: Entropy Bonus Koeffizient (typisch $c_2 = 0.01$)
- $S[\pi_\theta](s_t) = -\sum_a \pi_\theta(a \mid s_t) \log \pi_\theta(a \mid s_t)$: Entropy (fördert Exploration)

---

### 4.6 State Representation für Dispatching

**Problem:** Direkter MDP-Zustand $s_t = (t, B_t, \{(r_i, d_i, \text{status}_i)\}_{i \in T})$ hat variable Dimensionalität (abhängig von $n$).

**Lösung: Fixed-Size Feature Vector**

**Feature-Vektor** $\phi(s_t) \in \mathbb{R}^d$ mit $d = 4n + 1$:

$$\phi(s_t) = \begin{pmatrix}
b_t \\
f_1(s_t) \\
\vdots \\
f_n(s_t)
\end{pmatrix}$$

wobei:
- $b_t \in \{0, 1\}$: Bottleneck frei (1) oder belegt (0)
- $f_i(s_t) \in \mathbb{R}^4$: Features für Zug $i$:
  $$f_i(s_t) = \begin{pmatrix}
    \mathbb{1}_{\text{waiting}}(i) \\
    \frac{\max(0, t - d_i)}{H} \\
    \frac{r_i}{H} \\
    \frac{d_i}{H}
  \end{pmatrix}$$
  
  wobei $\mathbb{1}_{\text{waiting}}(i) = 1$ gdw. Zug $i$ wartet, sonst 0.

**Eigenschaften:**
- **Fixed Size:** $d = 4n + 1$ (z.B. $d = 61$ für $n = 15$)
- **Normalisiert:** Werte in $[0, 1]$ für bessere NN-Performance
- **Interpretierbar:** Jedes Feature hat klare Bedeutung

**Problem:** Nicht skalierbar auf variable $n$ → für verschiedene Szenarien ($n \in [15, 32]$) benötigt man verschiedene Modelle.

**Alternative (nicht implementiert):** Graph Neural Networks (GNN) mit variabler Knotenzahl.

---

## 5. Curriculum Learning

### 5.1 Grundkonzept

**Motivation:** Deep RL konvergiert oft langsam oder gar nicht, wenn Task zu schwer ist.

**Curriculum Learning (Bengio et al., 2009):** Trainiere Agent auf Sequenz von Tasks steigender Schwierigkeit:
$$\mathcal{T}_1 \to \mathcal{T}_2 \to \ldots \to \mathcal{T}_K$$

**Intuition:** Ähnlich wie beim menschlichen Lernen (erst Grundlagen, dann Komplexität).

**Für Dispatching:**
- **Easy:** Wenige Züge ($n = 15$), uniforme Deadlines
- **Medium:** Mehr Züge ($n = 20$), gemischte Deadlines
- **Hard:** Viele Züge ($n = 30$), heterogene Deadlines

---

### 5.2 Formalisierung

**Task Distribution:** $\mathcal{D}_k$ über MDP-Parameter (z.B. $n$, Deadline-Verteilung)

**Curriculum:** Sequenz von Distributionen
$$\mathcal{D}_1, \mathcal{D}_2, \ldots, \mathcal{D}_K$$

mit steigendem Schwierigkeitsgrad $\rho(\mathcal{D}_k) < \rho(\mathcal{D}_{k+1})$ (informell).

**Training:**
```
Für k = 1, ..., K:
    Trainiere π_θ auf Tasks aus D_k für N_k Steps
    Verwende π_θ als Initialisierung für D_{k+1}
```

**Transfer Learning:** Policy $\pi_\theta$ wird von $\mathcal{D}_k$ auf $\mathcal{D}_{k+1}$ transferiert.

---

### 5.3 Theoretische Fundierung

**Theorem (Narvekar et al., 2020, informell):**  
Unter bestimmten Bedingungen (Task-Similarität, graduelle Schwierigkeitssteigerung) führt Curriculum Learning zu:
1. Schnellerer Konvergenz (weniger Samples bis Threshold-Performance)
2. Besserer finaler Performance
3. Robusterer Lösung (bessere Generalisierung)

**Bedingungen:**
- **Task Similarity:** $\mathcal{T}_k$ und $\mathcal{T}_{k+1}$ müssen ähnlich sein (gemeinsame Struktur)
- **Gradualität:** Schwierigkeit steigt nicht zu schnell
- **Transfer:** Features/Policy von $\mathcal{T}_k$ müssen auf $\mathcal{T}_{k+1}$ anwendbar sein

**Für unser Problem:**
- ✅ Task Similarity: Alle Szenarien haben gleiche Struktur (Engstelle, Züge, Deadlines)
- ✅ Gradualität: Szenarien A → D → E → H → I → L steigen in $n$ und Komplexität
- ⚠️ Transfer: Fixed Observation Space ($d = 4n + 1$) limitiert Transfer zwischen verschiedenen $n$

---

## 6. Evaluation Metrics

### 6.1 Standard-Metriken für Scheduling

**Completion Time** $C_i$: Zeitpunkt, zu dem Zug $i$ Engstelle verlassen hat

**Tardiness (Verspätung):**
$$T_i = \max(0, C_i - d_i)$$

**Lateness (kann negativ sein):**
$$L_i = C_i - d_i$$

**Total Tardiness:**
$$\sum_{i=1}^{n} T_i$$

**Maximum Tardiness:**
$$T_{\max} = \max_{i=1}^{n} T_i$$

**Average Tardiness:**
$$\bar{T} = \frac{1}{n} \sum_{i=1}^{n} T_i$$

**Weighted Total Tardiness (mit Prioritäten $w_i$):**
$$\sum_{i=1}^{n} w_i T_i$$

---

### 6.2 Statistische Metriken

**Standard Deviation:**
$$\sigma_T = \sqrt{\frac{1}{n} \sum_{i=1}^{n} (T_i - \bar{T})^2}$$

**Percentiles:**
- **P95 Tardiness:** 95%-Quantil der Verspätungsverteilung
- Interpretation: 95% der Züge haben höchstens diese Verspätung

**Completion Rate:**
$$\rho = \frac{\text{Anzahl fertiggestellter Züge}}{n}$$

(sollte idealerweise $\rho = 1$ sein)

---

### 6.3 RL-spezifische Metriken

**Episode Return:**
$$G = \sum_{t=0}^{T} \gamma^t r_t$$

**Average Return über $N$ Episodes:**
$$\bar{G} = \frac{1}{N} \sum_{j=1}^{N} G_j$$

**Success Rate:**
$$\rho_{\text{success}} = \frac{\text{Anzahl erfolgreicher Episodes (Completion Rate = 100\%)}}{N}$$

**Sample Efficiency:**
- Anzahl Environment-Steps bis Threshold-Performance erreicht
- Vergleicht verschiedene Algorithmen/Hyperparameter

---

### 6.4 Approximation Ratio (für Heuristiken)

**Definition:**
$$\alpha = \frac{Z_{\text{heur}}}{Z_{\text{opt}}}$$

wobei:
- $Z_{\text{heur}}$: Zielfunktionswert der Heuristik
- $Z_{\text{opt}}$: Optimaler Zielfunktionswert (untere Schranke)

**Für Minimierungsprobleme:** $\alpha \geq 1$ (besser = näher an 1)

**Praktische Berechnung:**
- Exakte Lösung oft nicht praktikabel (NP-hard)
- Alternative: Vergleich mit bester bekannter Heuristik oder MIP-Lösung

---

## 7. Benchmarking und Vergleichbarkeit

### 7.1 Experimentelles Design

**Ziel:** Faire Vergleichbarkeit verschiedener Dispatching-Strategien.

**Prinzipien:**
1. **Identische Instanzen:** Alle Strategien werden auf exakt denselben Szenarien evaluiert
2. **Determinismus:** Szenarien mit festem Seed generiert → Reproduzierbarkeit
3. **Multi-Seed Evaluation (für RL):** Mehrere Seeds (z.B. 5) zur Erfassung von Variabilität
4. **Statistische Signifikanz:** Konfidenzintervalle, t-Tests bei Bedarf

**No-Free-Lunch Theorem (Wolpert & Macready, 1997):**  
Keine Heuristik ist universell optimal über alle Probleminstanzen.  
→ Wichtig: Evaluation auf diversen, repräsentativen Szenarien

---

### 7.2 Szenario-Design

**Diverse Test-Suite:** Szenarien sollten verschiedene Charakteristika abdecken:

**Parameter zu variieren:**
- $n$: Anzahl Züge (15 bis 32)
- Release Time Distribution: uniform, clustered (Peaks), sparse
- Deadline Distribution: tight (alle ähnlich), mixed (heterogen), extreme
- Bottleneck Travel Time: kurz (5), mittel (10), lang (15)

**Beispiel-Szenarien:**
1. **Scenario A (Tight Deadlines):** $n=15$, Deadlines eng beieinander, uniform releases
2. **Scenario B (Mixed Deadlines):** $n=15$, Deadlines heterogen (Spread 10-20)
3. **Scenario H (Non-Uniform):** $n=15$, Deadlines und Releases nicht-uniform
4. **Scenario E (Balanced Load):** $n=30$, uniform verteilt über Horizont

---

### 7.3 Statistische Tests

**Problem:** Sind Unterschiede zwischen Strategien statistisch signifikant?

**Paired t-Test:**
- Vergleiche Strategien A und B auf $N$ Szenarien
- Null-Hypothese $H_0$: $\mu_A = \mu_B$ (kein Unterschied)
- Test-Statistik: $t = \frac{\bar{d}}{\sigma_d / \sqrt{N}}$ wobei $\bar{d} = \frac{1}{N} \sum_{i=1}^{N} (x_{A,i} - x_{B,i})$
- Signifikanzniveau: $\alpha = 0.05$ (typisch)

**Wilcoxon Signed-Rank Test:**
- Nicht-parametrische Alternative (keine Normalverteilungsannahme)
- Basiert auf Rangordnungen statt absoluten Werten

**Multiple Comparison Correction:**
- Bei Vergleich von $k$ Strategien: Bonferroni-Korrektur ($\alpha' = \alpha / \binom{k}{2}$)
- Verhindert False Positives durch multiples Testen

---

## 8. Exploration vs. Exploitation in RL

### 8.1 Grundproblem

**Exploration-Exploitation Trade-off:**
- **Exploitation:** Nutze beste bekannte Aktion (maximiere sofortigen Reward)
- **Exploration:** Probiere neue Aktionen aus (lerne mehr über Environment)

**Dilemma:** Zu viel Exploitation → Agent verpasst bessere Lösungen  
Zu viel Exploration → Agent verschwendet Zeit mit schlechten Aktionen

---

### 8.2 Entropy Regularization

**Idee:** Füge Policy-Entropy als Bonus zur Zielfunktion hinzu.

**Entropy einer Policy:**
$$H(\pi_\theta(s)) = -\sum_{a \in A} \pi_\theta(a \mid s) \log \pi_\theta(a \mid s)$$

**Eigenschaften:**
- $H = 0$: Deterministische Policy (keine Exploration)
- $H = \log |A|$: Uniforme Policy (maximale Exploration)

**Modified Objective:**
$$J(\theta) = \mathbb{E}_{\tau \sim \pi_\theta}\left[\sum_{t=0}^{T} r_t + \beta H(\pi_\theta(s_t))\right]$$

wobei $\beta > 0$ der Entropy-Koeffizient ist.

**Effekt:**
- Höheres $\beta$ → mehr Exploration (Policy bleibt "breit")
- Niedrigeres $\beta$ → mehr Exploitation (Policy konvergiert zu deterministisch)

**Typische Werte:**
- $\beta = 0.01$: Moderate Exploration (Standard in PPO)
- $\beta = 0.0$: Keine Entropy-Regularization (nur Exploitation)

---

### 8.3 Learning Rate Schedule

**Motivation:** Hohe Learning Rate zu Beginn (schnelles Lernen), niedrige LR später (Feintuning).

**Exponential Decay:**
$$\alpha_t = \alpha_0 \cdot e^{-\lambda t}$$

**Linear Decay:**
$$\alpha_t = \alpha_0 \cdot \left(1 - \frac{t}{T}\right)$$

**Step Decay:**
$$\alpha_t = \alpha_0 \cdot \gamma^{\lfloor t / k \rfloor}$$

wobei $\gamma < 1$ und $k$ die Schrittgröße.

**Praktische Wahl:** Oft konstante LR in PPO, da Clip-Mechanismus Updates stabilisiert.

---

## 9. Zusammenfassung: Theoretische Fundierung der Methodik

### Dispatching-Problem
- Formalisierung als $1 \mid r_i \mid \sum T_i$ (NP-hard)
- Kleine bis mittlere Instanzen ($n \in [15, 32]$) erlauben exakte und heuristische Verfahren

### Greedy-Heuristiken
- **FCFS:** $O(n \log n)$, fair, nicht optimal
- **EDD:** $O(n \log n)$, optimal für $1 \mid\mid L_{\max}$, gute Heuristik für $\sum T_i$

### Optimierung (MIP)
- Exakte Formulierung mit $O(n \cdot H)$ binären Variablen
- Receding Horizon für Online-Anwendung
- Lösbar in < 1 Sekunde für $n \leq 32$

### Reinforcement Learning (PPO)
- MDP-Formulierung mit deterministischen Übergängen
- Policy Gradient mit Clipping für stabile Updates
- GAE($\gamma, \lambda$) für Advantage Estimation
- Fixed-Size State Representation ($d = 4n + 1$)

### Curriculum Learning
- Sequenz von Tasks steigender Schwierigkeit
- Theoretisch fundiert (unter Task-Similaritätsbedingungen)
- Transfer Learning zwischen Szenarien

### Evaluation
- Standard-Metriken: $\bar{T}, T_{\max}, \text{P95}$
- RL-Metriken: Episode Return, Success Rate
- Statistische Tests für Signifikanz

### Exploration
- Entropy Regularization fördert breite Policy
- Trade-off zwischen Exploration und Exploitation

---

## Literaturhinweise (Auswahl)

**Scheduling Theory:**
- Graham, R. L., et al. (1979). "Optimization and approximation in deterministic sequencing and scheduling." *Annals of Discrete Mathematics*.
- Carlier, J. (1982). "The one-machine sequencing problem." *European Journal of Operational Research*.
- Lenstra, J. K., et al. (1977). "Complexity of machine scheduling problems." *Annals of Discrete Mathematics*.

**Mixed-Integer Programming:**
- Wolsey, L. A. (1998). *Integer Programming*. Wiley.
- Pinedo, M. (2016). *Scheduling: Theory, Algorithms, and Systems*. Springer.

**Reinforcement Learning:**
- Sutton, R. S., & Barto, A. G. (2018). *Reinforcement Learning: An Introduction*. MIT Press.
- Schulman, J., et al. (2017). "Proximal Policy Optimization Algorithms." *arXiv:1707.06347*.
- Schulman, J., et al. (2016). "High-Dimensional Continuous Control Using Generalized Advantage Estimation." *ICLR*.

**Curriculum Learning:**
- Bengio, Y., et al. (2009). "Curriculum Learning." *ICML*.
- Narvekar, S., et al. (2020). "Curriculum Learning for Reinforcement Learning Domains: A Framework and Survey." *JMLR*.

**Applications:**
- D'Ariano, A., et al. (2007). "Conflict Resolution and Train Speed Coordination for Solving Real-Time Railway Traffic Control Problems." *Transportation Research Part C*.
- Lusby, R. M., et al. (2011). "Railway Track Allocation: Models and Methods." *OR Spectrum*.

---

**Ende der Theoretischen Grundlagen**

Diese Sektion bietet das mathematische und algorithmische Fundament, auf dem die spätere Methodologie-Sektion der Thesis aufbaut. Alle hier eingeführten Formeln und Konzepte werden in der Implementation verwendet.
