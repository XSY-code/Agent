"""第 12 课：简化 DDPG，把一维质点停在原点。"""

from __future__ import annotations

import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import MLP, PointMass, moving_average


def soft_update(target, online, tau=0.05):
    for i in range(len(online.W)):
        target.W[i] = (1 - tau) * target.W[i] + tau * online.W[i]
        target.b[i] = (1 - tau) * target.b[i] + tau * online.b[i]


def train(episodes=220, gamma=0.95, seed=0):
    env = PointMass(seed=seed)
    rng = np.random.default_rng(seed)
    actor = MLP([2, 32, 1], seed=seed)
    critic = MLP([3, 32, 1], seed=seed + 1)
    actor_t = actor.copy()
    critic_t = critic.copy()
    buf = deque(maxlen=4000)
    scores = []
    noise = 0.3
    for _ in range(episodes):
        obs = env.reset()
        total = 0.0
        done = False
        while not done:
            a = float(np.tanh(actor.forward(obs)[0, 0]) + rng.normal(0, noise))
            a = float(np.clip(a, -1, 1))
            nobs, r, done = env.step(a)
            buf.append((obs, a, r, nobs, done))
            obs = nobs
            total += r
            if len(buf) >= 64:
                idx = rng.choice(len(buf), size=64, replace=False)
                batch = [buf[i] for i in idx]
                S = np.array([b[0] for b in batch])
                A = np.array([b[1] for b in batch]).reshape(-1, 1)
                R = np.array([b[2] for b in batch])
                NS = np.array([b[3] for b in batch])
                D = np.array([b[4] for b in batch], dtype=float)
                na = np.tanh(actor_t.forward(NS))
                q_next = critic_t.forward(np.c_[NS, na])[:, 0]
                y = R + gamma * (1.0 - D) * q_next
                sa = np.c_[S, A]
                q = critic.forward(sa)[:, 0]
                dout = ((q - y) * 2.0 / len(batch)).reshape(-1, 1)
                gW, gb = critic.backward(dout)
                critic.apply_grads(gW, gb, 0.01)

                # 策略梯度：最大化 Q(s, mu(s))。先算 dQ/da，再传回 actor。
                a_pi = np.tanh(actor.forward(S))
                sa_pi = np.c_[S, a_pi]
                critic.forward(sa_pi)
                # 数值近似 dQ/da，避免再手写 critic 对输入的反向
                eps = 1e-3
                q_pos = critic.forward(np.c_[S, a_pi + eps])[:, 0]
                q_neg = critic.forward(np.c_[S, a_pi - eps])[:, 0]
                dq_da = (q_pos - q_neg) / (2 * eps)
                # a = tanh(z)，da/dz = 1 - a^2；上升 Q 等价于下降 -Q
                dz = (-dq_da * (1.0 - a_pi[:, 0] ** 2) / len(batch)).reshape(-1, 1)
                actor.forward(S)
                gW, gb = actor.backward(dz)
                actor.apply_grads(gW, gb, 0.005)
                soft_update(actor_t, actor)
                soft_update(critic_t, critic)
        scores.append(total)
        noise = max(0.05, noise * 0.99)
    return actor, scores


def evaluate(actor, n=20, seed=1):
    env = PointMass(seed=seed)
    totals = []
    for _ in range(n):
        obs = env.reset()
        total = 0.0
        done = False
        while not done:
            a = float(np.tanh(actor.forward(obs)[0, 0]))
            obs, r, done = env.step(a)
            total += r
        totals.append(total)
    return float(np.mean(totals))


def main():
    actor, scores = train()
    print("第 12 课 DDPG + 一维质点")
    print("随机动作的平均回报大约在 -40 附近，越接近 0 越好。")
    print("前 20 局平均回报:", round(float(np.mean(scores[:20])), 3))
    print("后 20 局平均回报:", round(moving_average(scores, 20), 3))
    print("无噪声评估平均回报:", round(evaluate(actor), 3))


if __name__ == "__main__":
    main()
