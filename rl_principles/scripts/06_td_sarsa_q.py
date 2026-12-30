"""第 6 课：悬崖行走上比较 SARSA 与 Q-learning。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import CliffWalking, epsilon_greedy, moving_average


def run_sarsa(episodes=400, alpha=0.5, gamma=1.0, epsilon=0.1, seed=0):
    env = CliffWalking()
    rng = np.random.default_rng(seed)
    Q = np.zeros((env.n_states, env.n_actions))
    scores = []
    for _ in range(episodes):
        s = env.reset()
        a = epsilon_greedy(Q[s], epsilon, rng)
        total = 0.0
        for _ in range(200):
            ns, r, done = env.step(a)
            na = epsilon_greedy(Q[ns], epsilon, rng)
            target = r if done else r + gamma * Q[ns, na]
            Q[s, a] += alpha * (target - Q[s, a])
            s, a = ns, na
            total += r
            if done:
                break
        scores.append(total)
    return Q, scores


def run_q_learning(episodes=400, alpha=0.5, gamma=1.0, epsilon=0.1, seed=0):
    env = CliffWalking()
    rng = np.random.default_rng(seed)
    Q = np.zeros((env.n_states, env.n_actions))
    scores = []
    for _ in range(episodes):
        s = env.reset()
        total = 0.0
        for _ in range(200):
            a = epsilon_greedy(Q[s], epsilon, rng)
            ns, r, done = env.step(a)
            target = r if done else r + gamma * np.max(Q[ns])
            Q[s, a] += alpha * (target - Q[s, a])
            s = ns
            total += r
            if done:
                break
        scores.append(total)
    return Q, scores


def greedy_path(Q):
    env = CliffWalking()
    s = env.reset()
    path = [env.pos]
    total = 0.0
    for _ in range(30):
        a = int(np.argmax(Q[s]))
        s, r, done = env.step(a)
        path.append(env.pos)
        total += r
        if done:
            break
    return path, total


def main():
    Qs, ss = run_sarsa()
    Qq, sq = run_q_learning()
    print("第 6 课 SARSA vs Q-learning（悬崖行走）")
    print("SARSA 后 50 局平均回报:", round(moving_average(ss, 50), 2))
    print("Q-learning 后 50 局平均回报:", round(moving_average(sq, 50), 2))
    print("SARSA 贪婪路径长度:", len(greedy_path(Qs)[0]) - 1, "回报", greedy_path(Qs)[1])
    print("Q-learning 贪婪路径长度:", len(greedy_path(Qq)[0]) - 1, "回报", greedy_path(Qq)[1])
    print("说明：训练时仍有 epsilon 探索。SARSA 会把探索时可能掉崖算进价值，路径往往更靠上；")
    print("Q-learning 瞄准贪婪最优，训练平均回报可能更低，但贪婪路径更贴悬崖、更短。")


if __name__ == "__main__":
    main()
