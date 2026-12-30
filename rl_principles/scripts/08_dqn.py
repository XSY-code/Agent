"""第 8 课：用单隐藏层网络近似 Q，在格子世界上做 DQN。"""

from __future__ import annotations

import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import MLP, GridWorld, epsilon_greedy, moving_average, one_hot


def q_values(net, states, n_states):
    x = one_hot(states, n_states)
    return net.forward(x)


def train(episodes=350, gamma=0.95, lr=0.05, batch=32, seed=0):
    env = GridWorld(slip=0.0, seed=seed)
    rng = np.random.default_rng(seed)
    online = MLP([env.n_states, 32, env.n_actions], seed=seed)
    target = online.copy()
    buf = deque(maxlen=2000)
    scores = []
    steps = 0
    eps = 0.3
    for ep in range(episodes):
        s = env.reset()
        total = 0.0
        for _ in range(40):
            q = q_values(online, [s], env.n_states)[0]
            a = epsilon_greedy(q, eps, rng)
            ns, r, done = env.step(a)
            buf.append((s, a, r, ns, done))
            s = ns
            total += r
            steps += 1
            if len(buf) >= batch:
                idx = rng.choice(len(buf), size=batch, replace=False)
                batch_data = [buf[i] for i in idx]
                bs = np.array([t[0] for t in batch_data])
                ba = np.array([t[1] for t in batch_data])
                br = np.array([t[2] for t in batch_data])
                bns = np.array([t[3] for t in batch_data])
                bd = np.array([t[4] for t in batch_data], dtype=float)
                q_next = q_values(target, bns, env.n_states)
                y = br + gamma * (1.0 - bd) * np.max(q_next, axis=1)
                q_pred = q_values(online, bs, env.n_states)
                dout = np.zeros_like(q_pred)
                dout[np.arange(batch), ba] = (q_pred[np.arange(batch), ba] - y) * 2.0 / batch
                gW, gb = online.backward(dout)
                online.apply_grads(gW, gb, lr)
            if steps % 40 == 0:
                target.load(online)
            if done:
                break
        scores.append(total)
        eps = max(0.05, eps * 0.995)
    return online, scores


def greedy_eval(net, n=30, seed=1):
    env = GridWorld(slip=0.0, seed=seed)
    totals = []
    for _ in range(n):
        s = env.reset()
        total = 0.0
        for _ in range(40):
            q = q_values(net, [s], env.n_states)[0]
            a = int(np.argmax(q))
            s, r, done = env.step(a)
            total += r
            if done:
                break
        totals.append(total)
    return float(np.mean(totals))


def main():
    net, scores = train()
    print("第 8 课 DQN（格子世界 + 单隐藏层）")
    print("前 30 局平均回报:", round(float(np.mean(scores[:30])), 3))
    print("后 30 局平均回报:", round(moving_average(scores, 30), 3))
    print("贪婪评估平均回报:", round(greedy_eval(net), 3))
    env = GridWorld()
    s = env.reset()
    q = q_values(net, [s], env.n_states)[0]
    print("起点 Q:", np.round(q, 3), "最优动作:", env.ACTION_NAMES[int(np.argmax(q))])


if __name__ == "__main__":
    main()
