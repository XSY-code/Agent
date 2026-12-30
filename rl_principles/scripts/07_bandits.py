"""第 7 课：多臂老虎机上的 epsilon-greedy、UCB、Thompson 采样。"""

from __future__ import annotations

import numpy as np


TRUE_MEANS = np.array([0.1, 0.3, 0.5, 0.45, 0.2])


def pull(arm, rng):
    return float(rng.random() < TRUE_MEANS[arm])


def run_eps(steps=2000, eps=0.1, seed=0):
    rng = np.random.default_rng(seed)
    n = len(TRUE_MEANS)
    Q = np.zeros(n)
    N = np.zeros(n)
    rewards = []
    for t in range(steps):
        if rng.random() < eps:
            a = int(rng.integers(0, n))
        else:
            a = int(np.argmax(Q))
        r = pull(a, rng)
        N[a] += 1
        Q[a] += (r - Q[a]) / N[a]
        rewards.append(r)
    return np.array(rewards), Q


def run_ucb(steps=2000, c=1.2, seed=0):
    rng = np.random.default_rng(seed)
    n = len(TRUE_MEANS)
    Q = np.zeros(n)
    N = np.zeros(n)
    rewards = []
    for t in range(steps):
        if t < n:
            a = t
        else:
            bonus = c * np.sqrt(np.log(t + 1) / N)
            a = int(np.argmax(Q + bonus))
        r = pull(a, rng)
        N[a] += 1
        Q[a] += (r - Q[a]) / N[a]
        rewards.append(r)
    return np.array(rewards), Q


def run_thompson(steps=2000, seed=0):
    rng = np.random.default_rng(seed)
    n = len(TRUE_MEANS)
    alpha = np.ones(n)
    beta = np.ones(n)
    rewards = []
    for _ in range(steps):
        samples = rng.beta(alpha, beta)
        a = int(np.argmax(samples))
        r = pull(a, rng)
        alpha[a] += r
        beta[a] += 1 - r
        rewards.append(r)
    means = alpha / (alpha + beta)
    return np.array(rewards), means


def main():
    print("第 7 课 多臂老虎机")
    print("真实平均奖励:", TRUE_MEANS, "最优臂:", int(np.argmax(TRUE_MEANS)))
    for name, fn in [("eps-greedy", run_eps), ("UCB", run_ucb), ("Thompson", run_thompson)]:
        rewards, est = fn()
        print(
            f"{name:12s}  总奖励={rewards.sum():.0f}  "
            f"后 200 步平均={rewards[-200:].mean():.3f}  估计={np.round(est, 3)}"
        )


if __name__ == "__main__":
    main()
