"""第 13 课：Dyna-Q，真实交互一次后，再用模型多规划几步。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import GridWorld, epsilon_greedy, moving_average


def train(planning_steps=0, episodes=80, alpha=0.2, gamma=0.95, epsilon=0.1, seed=0):
    env = GridWorld(slip=0.0, seed=seed)
    rng = np.random.default_rng(seed)
    Q = np.zeros((env.n_states, env.n_actions))
    model = {}
    scores = []
    for _ in range(episodes):
        s = env.reset()
        total = 0.0
        for _ in range(40):
            a = epsilon_greedy(Q[s], epsilon, rng)
            ns, r, done = env.step(a)
            Q[s, a] += alpha * ((r if done else r + gamma * np.max(Q[ns])) - Q[s, a])
            model[(s, a)] = (ns, r, done)
            for _ in range(planning_steps):
                ps, pa = list(model.keys())[int(rng.integers(0, len(model)))]
                pns, pr, pd = model[(ps, pa)]
                Q[ps, pa] += alpha * ((pr if pd else pr + gamma * np.max(Q[pns])) - Q[ps, pa])
            s = ns
            total += r
            if done:
                break
        scores.append(total)
    return Q, scores


def main():
    print("第 13 课 Dyna-Q")
    for n in (0, 5, 20):
        _, scores = train(planning_steps=n)
        print(
            f"规划步数={n:2d}  前 15 局平均={np.mean(scores[:15]):.3f}  "
            f"后 15 局平均={moving_average(scores, 15):.3f}"
        )
    print("有规划时，前 15 局通常比 n=0 学得快。n=0 就是普通 Q-learning。")


if __name__ == "__main__":
    main()
