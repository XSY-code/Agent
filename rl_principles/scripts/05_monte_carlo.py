"""第 5 课：首次访问蒙特卡洛控制。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import GridWorld, discount_returns, epsilon_greedy, moving_average


def generate_episode(env, Q, epsilon, rng, max_steps=40):
    traj = []
    s = env.reset()
    for _ in range(max_steps):
        a = epsilon_greedy(Q[s], epsilon, rng)
        ns, r, done = env.step(a)
        traj.append((s, a, r))
        s = ns
        if done:
            break
    return traj


def mc_control(episodes=2500, gamma=0.95, epsilon=0.15, seed=0):
    env = GridWorld(slip=0.05, seed=seed)
    rng = np.random.default_rng(seed)
    Q = np.zeros((env.n_states, env.n_actions))
    returns_sum = np.zeros_like(Q)
    returns_cnt = np.zeros_like(Q)
    scores = []
    for _ in range(episodes):
        traj = generate_episode(env, Q, epsilon, rng)
        rewards = [r for _, _, r in traj]
        G = discount_returns(rewards, gamma)
        seen = set()
        total = 0.0
        for t, (s, a, r) in enumerate(traj):
            total += r
            if (s, a) in seen:
                continue
            seen.add((s, a))
            returns_sum[s, a] += G[t]
            returns_cnt[s, a] += 1
            Q[s, a] = returns_sum[s, a] / returns_cnt[s, a]
        scores.append(total)
    return Q, scores


def greedy_eval(Q, n=50, seed=1):
    env = GridWorld(slip=0.05, seed=seed)
    totals = []
    for _ in range(n):
        s = env.reset()
        total = 0.0
        for _ in range(40):
            a = int(np.argmax(Q[s]))
            s, r, done = env.step(a)
            total += r
            if done:
                break
        totals.append(total)
    return float(np.mean(totals))


def main():
    Q, scores = mc_control()
    print("第 5 课 首次访问蒙特卡洛控制")
    print("前 50 局平均回报:", round(float(np.mean(scores[:50])), 3))
    print("后 50 局平均回报:", round(moving_average(scores, 50), 3))
    print("贪婪评估 50 局平均回报:", round(greedy_eval(Q), 3))
    env = GridWorld()
    start = env.state_id(env.start)
    print("起点各动作 Q:", np.round(Q[start], 3), "最优:", env.ACTION_NAMES[int(np.argmax(Q[start]))])


if __name__ == "__main__":
    main()
