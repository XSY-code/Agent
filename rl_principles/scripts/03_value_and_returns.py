"""第 3 课：回报、折扣，以及给定策略下的价值迭代评估。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import GridWorld, discount_returns


def always_right_policy(n_states, n_actions):
    pi = np.zeros((n_states, n_actions))
    pi[:, 3] = 1.0  # 右
    return pi


def policy_evaluation(P, pi, gamma=0.95, theta=1e-8, max_iter=500):
    n_states = len(P)
    V = np.zeros(n_states)
    for _ in range(max_iter):
        delta = 0.0
        for s in range(n_states):
            v_old = V[s]
            v_new = 0.0
            for a, pa in enumerate(pi[s]):
                if pa == 0:
                    continue
                for prob, ns, r, done in P[s][a]:
                    v_new += pa * prob * (r + (0.0 if done else gamma * V[ns]))
            V[s] = v_new
            delta = max(delta, abs(v_old - v_new))
        if delta < theta:
            break
    return V


def main():
    env = GridWorld(slip=0.0)
    rewards = [ -0.04, -0.04, -0.04, 1.0 ]
    print("第 3 课 回报与价值")
    for gamma in (0.0, 0.9, 0.99):
        G = discount_returns(rewards, gamma)
        print(f"gamma={gamma:.2f}  从第一步看的回报 G0={G[0]:.4f}  逐步回报={np.round(G, 4)}")

    P = env.transitions()
    pi = always_right_policy(env.n_states, env.n_actions)
    V = policy_evaluation(P, pi, gamma=0.95)
    print("\n策略「一直向右」的 V(s)，按 4x4 格子打印：")
    print(np.round(V.reshape(4, 4), 3))
    print("起点价值 V(start) =", round(float(V[env.state_id(env.start)]), 3))
    print("终点是终止状态，价值按 0 处理。")


if __name__ == "__main__":
    main()
