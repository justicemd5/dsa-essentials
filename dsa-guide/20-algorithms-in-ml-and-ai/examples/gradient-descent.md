# Gradient Descent — Detailed Walkthrough

## Overview

Gradient descent is the workhorse optimization algorithm behind training most machine learning models. It iteratively adjusts parameters to minimize a loss function by following the direction of steepest descent — the negative gradient.

This document provides a thorough, algorithm-focused treatment: the update rule, learning rate dynamics, convergence criteria, variants (batch, stochastic, mini-batch), momentum, and the Adam optimizer.

---

## 1. The Core Update Rule

Given a loss function $\mathcal{L}(\theta)$ over parameters $\theta \in \mathbb{R}^d$, gradient descent updates parameters as:

$$
\theta_{t+1} = \theta_t - \eta \, \nabla \mathcal{L}(\theta_t)
$$

where:
- $\theta_t$ = parameter vector at step $t$
- $\eta$ = learning rate (step size), a positive scalar
- $\nabla \mathcal{L}(\theta_t)$ = gradient of the loss evaluated at $\theta_t$

### Intuition

The gradient $\nabla \mathcal{L}$ points in the direction of steepest **increase**. By moving in the **opposite** direction, we descend the loss surface toward a minimum.

```
    Loss L(θ)
    │
    │   ╲            The gradient ∇L points uphill.
    │    ╲           We step in the opposite direction: −∇L
    │     ╲
    │      ╲  ← θ_t is here
    │       ╲
    │        ╲        Step: θ_{t+1} = θ_t − η·∇L(θ_t)
    │         ╲╲
    │           ╲╲
    │             ╲___________  ← minimum θ*
    │
    └────────────────────────────── θ
          ←─── direction of −∇L
```

### 1D Example

Consider $\mathcal{L}(\theta) = (\theta - 3)^2$.

- Gradient: $\nabla \mathcal{L} = 2(\theta - 3)$
- Minimum at: $\theta^* = 3$

Starting at $\theta_0 = 0$ with $\eta = 0.1$:

```
Step   θ_t       ∇L(θ_t)      θ_{t+1} = θ_t − 0.1·∇L
────   ──────    ─────────     ────────────────────────
  0    0.000     −6.000        0.000 − 0.1·(−6) = 0.600
  1    0.600     −4.800        0.600 − 0.1·(−4.8) = 1.080
  2    1.080     −3.840        1.080 − 0.1·(−3.84) = 1.464
  3    1.464     −3.072        1.464 − 0.1·(−3.072) = 1.771
  4    1.771     −2.458        1.771 − 0.1·(−2.458) = 2.017
  ...
 15    2.906     −0.188        → 2.925
 20    2.976     −0.048        → 2.981
 30    2.998     −0.003        → 2.999     (converging to 3.0)
```

Each step, $\theta$ gets closer to 3.0 by a factor of $(1 - 2\eta) = 0.8$.

---

## 2. Learning Rate Effects

The learning rate $\eta$ is the single most important hyperparameter in gradient descent.

### 2.1 Learning Rate Too Small ($\eta \ll$ optimal)

```
Loss
  │╲
  │ ╲
  │  ╲
  │   ╲
  │    ╲
  │     ╲
  │      · · · · · · · · · · · · · · ·
  │                                    · · ·     Very slow convergence
  │                                         · · · · · · ___
  │
  └──────────────────────────────────────────────────────── Step
   0            50           100          150          200

  Problem: Many iterations needed, may get stuck in shallow local minima
  Each step is tiny: θ barely moves
```

**Characteristics:**
- Convergence is guaranteed (for convex problems) but painfully slow
- May get trapped in the nearest local minimum or saddle point
- Wasted computation: hundreds of iterations for marginal progress

### 2.2 Learning Rate Too Large ($\eta \gg$ optimal)

```
Loss
  │
  │              ×                      × = parameter positions
  │             / \
  │            /   \       ×
  │           /     \     / \       ×
  │      ×   /       \   /   \     / \        ×
  │       \ /         \ /     \   /   \      / \
  │        ×           ×       \ /     \    /   \     DIVERGING!
  │                             ×       \  /     \   /
  │                                      ×        ×
  └──────────────────────────────────────────────────── Step

  Problem: Overshooting the minimum, oscillating, or diverging
  The parameter "bounces" across the valley
```

**Characteristics:**
- Parameter overshoots the minimum each step
- Oscillations grow in amplitude → loss **increases**
- Training becomes unstable or diverges entirely

### 2.3 Learning Rate Just Right

```
Loss
  │╲
  │ ╲
  │  \
  │   \
  │    ·
  │     ·
  │      ·
  │       ·
  │        · ·
  │            · · · · _____________    Converged!
  │
  └──────────────────────────────────── Step
   0       5       10      15      20

  Smooth, steady decrease in loss
  Converges in a reasonable number of iterations
```

**Typical good values:** $\eta \in [10^{-4}, 10^{-1}]$ depending on the problem and optimizer.

### 2.4 Learning Rate Schedules

In practice, the learning rate often changes during training:

| Schedule | Formula | Behavior |
|----------|---------|----------|
| Constant | $\eta_t = \eta_0$ | Simple, requires manual tuning |
| Step decay | $\eta_t = \eta_0 \cdot \gamma^{\lfloor t/s \rfloor}$ | Drop by factor $\gamma$ every $s$ steps |
| Exponential decay | $\eta_t = \eta_0 \cdot e^{-\lambda t}$ | Smooth exponential decrease |
| Cosine annealing | $\eta_t = \frac{\eta_0}{2}(1 + \cos(\pi t / T))$ | Smooth decrease to 0 |
| Warmup + decay | Linearly increase, then decay | Stabilizes early training |

```
η
│
│ ──────────────────────            Constant
│
│ ────╮                             Step decay
│     ╰────╮
│          ╰────╮
│               ╰─────────
│
│ ╲                                 Exponential decay
│  ╲╲
│    ╲╲╲
│       ╲╲╲╲╲_______________
│
│  ╱╲                               Cosine annealing
│ ╱   ╲
│╱     ╲
│       ╲╲
│         ╲╲╲_____
│
└───────────────────────── Step
```

---

## 3. Convergence Criteria

### When to stop iterating:

| Criterion | Condition | Typical Threshold |
|-----------|-----------|-------------------|
| Gradient norm | $\|\nabla \mathcal{L}(\theta_t)\| < \epsilon$ | $\epsilon = 10^{-6}$ |
| Loss change | $|\mathcal{L}(\theta_t) - \mathcal{L}(\theta_{t-1})| < \epsilon$ | $\epsilon = 10^{-8}$ |
| Parameter change | $\|\theta_t - \theta_{t-1}\| < \epsilon$ | $\epsilon = 10^{-7}$ |
| Maximum iterations | $t > T_{\max}$ | Problem-dependent |
| Validation loss | Val loss increases for $p$ consecutive epochs | $p = 5\text{–}10$ (early stopping) |

### Convergence Rate (Convex Case)

For an $L$-smooth convex function with $\eta = 1/L$:

$$
\mathcal{L}(\theta_T) - \mathcal{L}(\theta^*) \leq \frac{L \|\theta_0 - \theta^*\|^2}{2T}
$$

This is **sublinear convergence** at rate $O(1/T)$.

For $\mu$-strongly convex functions ($\mu > 0$):

$$
\|\theta_T - \theta^*\|^2 \leq \left(1 - \frac{\mu}{L}\right)^T \|\theta_0 - \theta^*\|^2
$$

This is **linear convergence** (exponential decrease). The **condition number** $\kappa = L/\mu$ controls the speed: higher $\kappa$ means slower convergence (ill-conditioned problem).

```
Error
  │
  │╲         O(1/T) — sublinear              ╲         (1 − μ/L)^T — linear
  │ ╲         (convex)                         ╲        (strongly convex)
  │  ╲                                          ╲
  │   ╲                                          ╲
  │    ╲                                          ╲
  │     ╲╲                                         ╲
  │       ╲╲╲                                       ╲
  │          ╲╲╲╲╲                                    ╲
  │               ╲╲╲╲╲╲╲╲╲╲                          ╲
  │                          ╲╲╲╲╲ (slow tail)         └── (fast to zero)
  └─────────────────────────── T   └───────────────────── T
```

---

## 4. Batch vs Stochastic vs Mini-Batch

The three variants differ in **how much data** is used to estimate the gradient at each step.

### 4.1 Batch (Full) Gradient Descent

Computes the gradient using the **entire dataset** of $n$ samples:

$$
\theta_{t+1} = \theta_t - \eta \cdot \frac{1}{n} \sum_{i=1}^{n} \nabla \ell(\theta_t; x_i, y_i)
$$

```
    All n samples
    ┌──────────────────────────────────────────┐
    │ x₁  x₂  x₃  x₄  x₅  ...  x_{n-1}  x_n │
    └──────────────────────────────────────────┘
                        │
                  Compute gradient
                  using ALL samples
                        │
                        ▼
                  Single update: θ ← θ − η·∇L
```

**Properties:**
- ✓ True gradient — deterministic, smooth convergence
- ✓ Easily parallelizable (map-reduce over data)
- ✗ Expensive: O(n·d) per update
- ✗ For large datasets, one step may take minutes/hours
- ✗ Cannot escape local minima (no stochasticity)

### 4.2 Stochastic Gradient Descent (SGD)

Uses a **single random sample** to estimate the gradient:

$$
\theta_{t+1} = \theta_t - \eta \cdot \nabla \ell(\theta_t; x_i, y_i) \quad \text{where } i \sim \text{Uniform}(1, n)
$$

```
    Random single sample
    ┌────┐
    │ x_i │  ← randomly picked
    └────┘
       │
       ▼
    Compute gradient        Noisy but unbiased estimate:
    using 1 sample          E[∇ℓ(θ; x_i)] = ∇L(θ)
       │
       ▼
    Update: θ ← θ − η·∇ℓ
```

**Properties:**
- ✓ Very cheap per update: O(d)
- ✓ Can escape local minima (gradient noise acts as regularizer)
- ✓ Can start learning from just one example
- ✗ Very noisy — loss fluctuates wildly
- ✗ Requires decreasing learning rate for convergence ($\eta_t \to 0$)
- ✗ Poor hardware utilization (no vectorization benefit)

### 4.3 Mini-Batch Gradient Descent

The practical compromise — uses a **batch of $B$ random samples**:

$$
\theta_{t+1} = \theta_t - \eta \cdot \frac{1}{B} \sum_{i \in \mathcal{B}_t} \nabla \ell(\theta_t; x_i, y_i)
$$

where $\mathcal{B}_t$ is a random mini-batch of size $B$ (typically 32, 64, 128, or 256).

```
    Mini-batch of B samples
    ┌─────────────────────┐
    │ x₃  x₇  x₁₂ ... x₅│  ← random subset of size B
    └─────────────────────┘
                │
                ▼
          Compute gradient
          using B samples          Variance reduced by factor B:
                │                  Var[∇] = Var[SGD] / B
                ▼
          Update: θ ← θ − η·∇L_B
```

**Properties:**
- ✓ Reduces gradient variance by factor $B$ vs SGD
- ✓ Efficient vectorized computation on GPUs
- ✓ Some noise remains (helpful for escaping local minima)
- ✓ Standard approach in deep learning
- Typical $B$: 32–256 (tunable hyperparameter)

### 4.4 Side-by-Side Comparison

```
                    Batch GD                SGD                  Mini-Batch
                    ─────────               ─────                ──────────
Convergence
path in          ╲                        ╲   ╱╲               ╲
parameter         ╲                        ╲ ╱  ╲               ╲╱╲
space              ╲                        ╳    ╲               ╲  ╲
(θ₁, θ₂)           ╲                      ╱╲    ╲╱              ╲  ╲╱
                     ╲                    ╱  ╲   ╱╲               ╲ ╱╲
                      ╲                  ╱    ╲ ╱  ╲               ╲   ╲
                       ●                ╱      ●                    ╲   ●
                    (smooth             (very noisy              (moderately
                     spiral)             zigzag)                  smooth)

Loss vs
step:            ╲                     ╱╲╱╲                    ╱╲
                  ╲╲                  ╱╲  ╲╱╲                 ╱╲ ╲╱╲
                    ╲╲               ╱  ╲╱  ╲╱              ╱  ╲╱  ╲╲
                      ╲╲___        ╱╲  ╱╲╲╱╲╱╲            ╱╲╱╲ ╲╲╲╲╲___
                                   ╱╲╱╲ ╲╲╲╲╲___

Updates
per epoch:         1                    n                    n/B

Gradient
accuracy:        Exact ∇L             Noisy ∇ℓ_i           Moderate ∇L_B
```

### 4.5 Choosing the Variant

| Scenario | Best Variant | Reason |
|----------|-------------|--------|
| Small dataset (< 10K) | Batch GD | Can afford full gradient; stability |
| Large dataset (> 100K) | Mini-batch | Balance of speed and stability |
| Online learning (streaming) | SGD | Must process one sample at a time |
| GPU training | Mini-batch | Optimal hardware utilization |
| Very noisy data | Larger mini-batch | Reduces gradient variance |

---

## 5. Momentum

### 5.1 The Problem: Oscillation in Ravines

Standard GD oscillates across narrow valleys (high curvature) while making slow progress along them (low curvature):

```
    Standard GD in a ravine              With Momentum

    θ₂                                   θ₂
    │      ╱ ╲  ╱ ╲  ╱ ╲                │
    │     ╱   ╲╱   ╲╱   ╲               │     ╲
    │    ╱              ╲╱               │      ╲ ╲
    │   ╱                  ╲             │       ╲  ╲
    │  ╱                    ╲            │        ╲   ╲
    │ ╱                      ╲           │         ╲    ╲
    │╱                        ● min      │          ╲     ● min
    └──────────────────────── θ₁         └──────────────── θ₁

    Zigzags across the ravine,           Momentum damps oscillations
    slow overall progress                across the ravine and
                                         accelerates along it
```

### 5.2 Momentum Update Rule

Introduce a **velocity** vector $v$ that accumulates past gradients:

$$
v_{t+1} = \beta \, v_t + \nabla \mathcal{L}(\theta_t)
$$
$$
\theta_{t+1} = \theta_t - \eta \, v_{t+1}
$$

where $\beta \in [0, 1)$ is the momentum coefficient (typically $\beta = 0.9$).

### 5.3 How Momentum Works

The velocity accumulates gradients exponentially:

$$
v_t = \nabla \mathcal{L}(\theta_t) + \beta \nabla \mathcal{L}(\theta_{t-1}) + \beta^2 \nabla \mathcal{L}(\theta_{t-2}) + \cdots
$$

- **Consistent gradient direction** → velocity builds up → **faster progress** (acceleration)
- **Oscillating gradient direction** → past and present gradients cancel → **dampened oscillations**

```
    Without momentum:           With momentum (β = 0.9):

    gradient → → → → → →       velocity:  → → →→ →→→ →→→→ →→→→→
    (constant speed)            (builds up to ~10× speed since 1/(1−β) = 10)

    gradient → ← → ← → ←      velocity:  → · → · → ·
    (oscillation, no progress)  (cancellation, damped oscillation)
```

### 5.4 Nesterov Accelerated Gradient (NAG)

A refinement that "looks ahead" before computing the gradient:

$$
v_{t+1} = \beta \, v_t + \nabla \mathcal{L}(\theta_t - \eta \, \beta \, v_t)
$$
$$
\theta_{t+1} = \theta_t - \eta \, v_{t+1}
$$

The gradient is evaluated at the anticipated next position $\theta_t - \eta \beta v_t$, providing a corrective factor.

**Convergence advantage:** For strongly convex functions, NAG achieves $O(1/T^2)$ convergence vs $O(1/T)$ for vanilla GD — provably optimal for first-order methods (Nesterov, 1983).

---

## 6. Adaptive Learning Rate Methods

### 6.1 The Problem: One Learning Rate for All Parameters

Different parameters may need different step sizes:
- Parameters with frequently large gradients → need smaller steps
- Parameters with rarely occurring gradients → need larger steps

### 6.2 AdaGrad

Adapts the learning rate per parameter based on historical gradient magnitudes:

$$
G_t = G_{t-1} + g_t \odot g_t \qquad \text{(accumulate squared gradients)}
$$
$$
\theta_{t+1} = \theta_t - \frac{\eta}{\sqrt{G_t} + \epsilon} \odot g_t
$$

- ✓ Large past gradients → smaller effective learning rate
- ✗ Learning rate monotonically decreases → can stop learning too early

### 6.3 RMSProp

Fixes AdaGrad's aggressive decay with an exponential moving average:

$$
E[g^2]_t = \gamma \, E[g^2]_{t-1} + (1 - \gamma) \, g_t^2
$$
$$
\theta_{t+1} = \theta_t - \frac{\eta}{\sqrt{E[g^2]_t} + \epsilon} \, g_t
$$

Typical $\gamma = 0.999$. The moving average "forgets" old gradients, preventing premature decay.

### 6.4 Adam (Adaptive Moment Estimation)

The most popular optimizer in deep learning. Combines momentum (first moment) with RMSProp (second moment):

**Algorithm:**

```
Initialize: θ₀, m₀ = 0, v₀ = 0, t = 0
Hyperparameters: η = 0.001, β₁ = 0.9, β₂ = 0.999, ε = 1e-8

for each training step:
    t ← t + 1
    g_t ← ∇L(θ_{t-1})                         // Compute gradient

    m_t ← β₁ · m_{t-1} + (1 − β₁) · g_t      // Update biased 1st moment
    v_t ← β₂ · v_{t-1} + (1 − β₂) · g_t²     // Update biased 2nd moment

    m̂_t ← m_t / (1 − β₁ᵗ)                     // Bias-corrected 1st moment
    v̂_t ← v_t / (1 − β₂ᵗ)                     // Bias-corrected 2nd moment

    θ_t ← θ_{t-1} − η · m̂_t / (√v̂_t + ε)    // Update parameters
```

### Why Bias Correction?

Since $m_0 = 0$ and $v_0 = 0$, early estimates are biased toward zero. The correction factor compensates:

```
Step t=1: β₁ = 0.9
  m₁ = 0.9·0 + 0.1·g₁ = 0.1·g₁          (biased: only 10% of g₁)
  m̂₁ = 0.1·g₁ / (1 − 0.9¹) = g₁         (corrected: full g₁)

Step t=10:
  1 − β₁¹⁰ = 1 − 0.9¹⁰ = 0.651          (correction becomes smaller)

Step t=100:
  1 − β₁¹⁰⁰ ≈ 1.0                        (correction negligible)
```

### 6.5 Comparison of Optimizers

```
    Optimization landscape (2D slice, contours = equal loss):

    SGD:                    SGD + Momentum:          Adam:
    ╭────────────╮          ╭────────────╮           ╭────────────╮
    │ × →        │          │ ×                      │ ×          │
    │   ↓        │          │  ╲                     │  ╲         │
    │  ← ↑       │          │   ╲                    │   ╲        │
    │    ↓       │          │    ╲                   │    ╲       │
    │   → ↓      │          │     ╲                  │     ↘      │
    │    ← ↑     │          │      ╲                 │      ↘     │
    │     ↓      │          │       ╲                │       ↘    │
    │    → ● min │          │        ● min           │        ● min│
    ╰────────────╯          ╰────────────╯           ╰────────────╯
    Slow zigzag             Accelerated, some         Direct path,
                            overshoot                 adaptive steps
```

### Summary Table

| Optimizer | Update Rule (simplified) | Pros | Cons |
|-----------|------------------------|------|------|
| SGD | $\theta - \eta g$ | Simple, generalizes well | Slow, sensitive to $\eta$ |
| Momentum | $\theta - \eta(\beta v + g)$ | Faster in ravines | One extra hyperparameter |
| NAG | Lookahead + momentum | Theoretically optimal rate | Slightly more complex |
| AdaGrad | $\theta - \frac{\eta}{\sqrt{G}} g$ | Good for sparse gradients | Learning rate vanishes |
| RMSProp | $\theta - \frac{\eta}{\sqrt{E[g^2]}} g$ | Fixes AdaGrad decay | Not published formally |
| Adam | Momentum + RMSProp + bias correction | Robust default choice | May generalize worse than SGD |

---

## 7. Practical Numerical Example: 2D Gradient Descent

### Problem

Minimize $f(\theta_1, \theta_2) = \theta_1^2 + 10 \theta_2^2$ (an elongated bowl).

- Gradient: $\nabla f = (2\theta_1, \; 20\theta_2)$
- Minimum at: $(\theta_1^*, \theta_2^*) = (0, 0)$
- Condition number: $\kappa = L/\mu = 20/2 = 10$ (moderately ill-conditioned)

Starting at $\theta_0 = (8, 4)$, $\eta = 0.08$:

### Standard GD Trace

```
Step  θ₁        θ₂        f(θ)         ‖∇f‖
────  ────────  ────────  ──────────   ──────
  0   8.000     4.000     224.000      82.46
  1   6.720     -2.400     91.69       50.41
  2   5.645      1.440     40.62       31.30
  3   4.742     -0.864     23.96       20.15
  4   3.983      0.518     15.55       13.63
  5   3.346     -0.311     11.17        9.66
  ...
 20   0.271     -0.001      0.073       0.54
 30   0.022      0.000      0.000       0.04
```

Notice: $\theta_2$ oscillates (sign flips each step) due to the high curvature in that direction ($\partial^2 f / \partial \theta_2^2 = 20$).

### With Momentum ($\beta = 0.9$)

```
Step  θ₁        θ₂        f(θ)         ‖∇f‖
────  ────────  ────────  ──────────   ──────
  0   8.000     4.000     224.000      82.46
  1   6.720     -2.400     91.69       50.41
  2   4.685      0.096     21.94       9.38
  3   3.024     -0.279      9.93       6.75
  4   1.733      0.125      3.16       3.60
  5   0.844     -0.034      0.72       1.70
  ...
 10   0.019      0.000      0.000       0.04
```

Momentum converges in ~10 steps vs ~30 for standard GD — the oscillation in $\theta_2$ is rapidly damped.

### Visualization of Paths

```
θ₂
  4 ┤ ×₀
    │  ╲
  2 ┤   ╲ . . . . . . . . momentum path
    │    ╲      ╱ ← standard GD oscillates
  0 ┤─────●────────────────────────
    │    ╱   (minimum)
 -2 ┤  ╱  ← standard GD undershoots
    │ ╱
 -4 ┤
    └──┬──┬──┬──┬──┬──┬──┬──┬── θ₁
       0  1  2  3  4  5  6  7  8

     Contour plot of f = θ₁² + 10θ₂²:

          θ₂
           │   ╭─────────╮    f = 200
           │  ╭┤ ╭─────╮ ├╮   f = 100
           │ ╭┤ ╭┤╭───╮├╮├╮   f = 50
     ──────┼─┤ ┤ ┤│ ● │├ ├ ├── θ₁
           │ ╰┤ ╰┤╰───╯├╯├╯
           │  ╰┤ ╰─────╯ ├╯
           │   ╰─────────╯
           │
     (elliptical contours: steep in θ₂, gentle in θ₁)
```

---

## 8. Gradient Descent for Common ML Models

### 8.1 Linear Regression

Model: $\hat{y} = X\theta$, Loss: $\mathcal{L} = \frac{1}{2n}\|X\theta - y\|^2$

Gradient: $\nabla \mathcal{L} = \frac{1}{n} X^T(X\theta - y)$

This is a convex, quadratic loss — GD converges to the global minimum. For small $d$, the closed-form solution $\theta^* = (X^T X)^{-1} X^T y$ is preferred.

### 8.2 Logistic Regression

Model: $p = \sigma(X\theta)$, Loss: $\mathcal{L} = -\frac{1}{n}\sum[y_i \log p_i + (1-y_i)\log(1-p_i)]$

Gradient: $\nabla \mathcal{L} = \frac{1}{n} X^T(\sigma(X\theta) - y)$

Also convex — GD finds the global optimum. No closed-form solution exists.

### 8.3 Neural Networks

Loss is **non-convex** in general. Gradient is computed via **backpropagation** (reverse-mode automatic differentiation).

```
Forward pass:              Backward pass (backprop):

Input x                    ∂L/∂θ₁
   ↓                          ↑
[Layer 1: θ₁]             [∂L/∂h₁ · ∂h₁/∂θ₁]     ← chain rule
   ↓ h₁                      ↑
[Layer 2: θ₂]             [∂L/∂h₂ · ∂h₂/∂h₁]
   ↓ h₂                      ↑
[Layer 3: θ₃]             [∂L/∂ŷ · ∂ŷ/∂h₂]
   ↓ ŷ                       ↑
[Loss L(ŷ, y)]            ∂L/∂ŷ   (known)
```

Backpropagation computes all gradients in O(n_params) time — the same order as a single forward pass. This is what makes training large neural networks feasible.

---

## 9. Common Pitfalls and Solutions

| Pitfall | Symptom | Solution |
|---------|---------|----------|
| Learning rate too high | Loss explodes or oscillates | Reduce $\eta$, use lr warmup |
| Learning rate too low | Loss decreases very slowly | Increase $\eta$, use lr finder |
| Vanishing gradients | Deep layers don't update | Residual connections, better init |
| Exploding gradients | Loss becomes NaN | Gradient clipping: $g \leftarrow g \cdot \min(1, c/\|g\|)$ |
| Saddle points | Loss plateaus | Momentum, Adam (noise helps escape) |
| Poor conditioning | Oscillation along some dimensions | Preconditioning, Adam, batch normalization |
| Overfitting | Train loss ↓, val loss ↑ | Early stopping, regularization, dropout |

---

## 10. Summary

```
┌─────────────────────────────────────────────────────────────────────┐
│                    GRADIENT DESCENT CHEAT SHEET                      │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  Core rule:     θ ← θ − η ∇L(θ)                                   │
│                                                                     │
│  Variants by data usage:                                            │
│    Batch:       Full dataset per step    — smooth, expensive        │
│    Stochastic:  1 sample per step        — noisy, cheap             │
│    Mini-batch:  B samples per step       — practical default        │
│                                                                     │
│  Enhancements:                                                      │
│    Momentum:    Accumulate velocity      — dampens oscillation      │
│    Adam:        Adaptive per-parameter   — robust default           │
│                                                                     │
│  Convergence:                                                       │
│    Convex:      O(1/T) sublinear                                    │
│    Str. convex: O((1−μ/L)^T) linear                                │
│    Non-convex:  ‖∇L‖² → 0 at rate O(1/√T)                         │
│                                                                     │
│  Key hyperparameters:                                               │
│    η (learning rate): Most critical, try [1e-4, 1e-1]              │
│    β (momentum):      Typically 0.9                                 │
│    B (batch size):    Typically 32–256                               │
│                                                                     │
│  Rule of thumb: Start with Adam (η=0.001), switch to SGD+momentum  │
│  with tuned schedule for best final performance.                    │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## References

1. Cauchy, A. "Méthode générale pour la résolution des systèmes d'équations simultanées," 1847. *(Original gradient descent paper)*
2. Robbins, H. & Monro, S. "A Stochastic Approximation Method," *Annals of Mathematical Statistics*, 1951. *(SGD foundations)*
3. Nesterov, Y. "A method of solving a convex programming problem with convergence rate O(1/k²)," *Soviet Mathematics Doklady*, 1983.
4. Kingma, D. & Ba, J. "Adam: A Method for Stochastic Optimization," ICLR 2015.
5. Ruder, S. "An Overview of Gradient Descent Optimization Algorithms," arXiv:1609.04747, 2016.
6. Goodfellow, I., Bengio, Y. & Courville, A. *Deep Learning*, MIT Press, 2016, Chapter 8.
