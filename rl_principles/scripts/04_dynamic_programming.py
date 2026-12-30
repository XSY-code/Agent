"""第 4 课：策略迭代与价值迭代。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import GridWorld


def q_from_v(P, V, s, a, gamma):
    q = 0.0
    for prob, ns, r, done in P[s][a]:
        q += prob * (r + (0.0 if done else gamma * V[ns]))
    return q


def policy_evaluation(P, pi, gamma, theta=1e-8):
    V = np.zeros(len(P))
    while True:
        delta = 0.0
        for s in range(len(P)):
            v = 0.0
            for a, pa in enumerate(pi[s]):
                if pa:
                    v += pa * q_from_v(P, V, s, a, gamma)
            delta = max(delta, abs(V[s] - v))
            V[s] = v
        if delta < theta:
            return V


def greedy_policy(P, V, gamma):
    n_states, n_actions = len(P), len(P[0])
    pi = np.zeros((n_states, n_actions))
    for s in range(n_states):
        qs = [q_from_v(P, V, s, a, gamma) for a in range(n_actions)]
        best = np.flatnonzero(np.isclose(qs, np.max(qs)))
        pi[s, best] = 1.0 / len(best)
    return pi


def policy_iteration(P, gamma=0.95):
    n_states, n_actions = len(P), len(P[0])
    pi = np.ones((n_states, n_actions)) / n_actions
    for i in range(50):
        V = policy_evaluation(P, pi, gamma)
        new_pi = greedy_policy(P, V, gamma)
        if np.allclose(new_pi, pi):
            return V, new_pi, i + 1
        pi = new_pi
    return V, pi, 50


def value_iteration(P, gamma=0.95, theta=1e-8):
    V = np.zeros(len(P))
    n_actions = len(P[0])
    it = 0
    while True:
        it += 1
        delta = 0.0
        for s in range(len(P)):
            v = max(q_from_v(P, V, s, a, gamma) for a in range(n_actions))
            delta = max(delta, abs(V[s] - v))
            V[s] = v
        if delta < theta or it > 500:
            break
    pi = greedy_policy(P, V, gamma)
    return V, pi, it


def print_policy(env, pi):
    arrows = np.array(env.ACTION_NAMES)
    grid = []
    for r in range(env.nrow):
        row = []
        for c in range(env.ncol):
            pos = (r, c)
            if pos == env.wall:
                row.append("墙")
            elif pos == env.goal:
                row.append("终")
            elif pos == env.trap:
                row.append("坑")
            else:
                a = int(np.argmax(pi[env.state_id(pos)]))
                row.append(arrows[a])
        grid.append(row)
    for row in grid:
        print(" ".join(f"{x:>2}" for x in row))


def rollout(env, pi, max_steps=20):
    s = env.reset()
    path = [env.pos]
    total = 0.0
    for _ in range(max_steps):
        a = int(np.argmax(pi[s]))
        s, r, done = env.step(a)
        path.append(env.pos)
        total += r
        if done:
            break
    return path, total


def main():
    env = GridWorld(slip=0.1)
    P = env.transitions()
    V_pi, pi_pi, n_pi = policy_iteration(P)
    V_vi, pi_vi, n_vi = value_iteration(P)
    print("第 4 课 动态规划  slip=0.1")
    print(f"策略迭代轮数: {n_pi}  起点价值: {V_pi[env.state_id(env.start)]:.3f}")
    print("策略迭代最优动作:")
    print_policy(env, pi_pi)
    print(f"价值迭代轮数: {n_vi}  起点价值: {V_vi[env.state_id(env.start)]:.3f}")
    print("价值迭代最优动作:")
    print_policy(env, pi_vi)
    path, total = rollout(env, pi_vi)
    print("按价值迭代策略走一局:", path, "回报", round(total, 3))
    print("两种方法起点价值差:", abs(V_pi[env.state_id(env.start)] - V_vi[env.state_id(env.start)]))


if __name__ == "__main__":
    main()
