"""第 9 课：带基线的 REINFORCE，环境为 CartPole。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import MLP, CartPole, discount_returns, moving_average, softmax


def policy_probs(net, obs):
    logits = net.forward(obs)
    return softmax(logits)


def train(episodes=700, gamma=0.99, lr=0.01, seed=0):
    env = CartPole(seed=seed)
    rng = np.random.default_rng(seed)
    pi = MLP([4, 64, 2], seed=seed)
    scores = []
    for _ in range(episodes):
        obs = env.reset()
        traj = []
        done = False
        while not done:
            p = policy_probs(pi, obs)[0]
            a = int(rng.choice(2, p=p))
            nobs, r, done = env.step(a)
            traj.append((obs, a, r, p))
            obs = nobs
        rewards = [t[2] for t in traj]
        G = discount_returns(rewards, gamma)
        G = (G - G.mean()) / (G.std() + 1e-6)
        # 累积策略梯度：对 logit 的梯度是 (p - onehot) * advantage
        acc_W = [np.zeros_like(w) for w in pi.W]
        acc_b = [np.zeros_like(b) for b in pi.b]
        for (obs, a, _, _), g in zip(traj, G):
            p = policy_probs(pi, obs)
            dout = p.copy()
            dout[0, a] -= 1.0
            # 梯度上升：参数 += lr * advantage * grad log pi
            # 等价于对交叉熵方向乘 -advantage，这里直接把 dout 设为 (p-onehot)*(-adv) 再做梯度下降
            adv = g
            dout *= adv
            gW, gb = pi.backward(dout)
            for i in range(len(pi.W)):
                acc_W[i] += gW[i]
                acc_b[i] += gb[i]
        scale = 1.0 / max(len(traj), 1)
        for i in range(len(pi.W)):
            pi.W[i] -= lr * acc_W[i] * scale
            pi.b[i] -= lr * acc_b[i] * scale
        scores.append(float(sum(rewards)))
    return pi, scores


def evaluate(pi, n=20, seed=1):
    env = CartPole(seed=seed)
    totals = []
    for _ in range(n):
        obs = env.reset()
        total = 0.0
        done = False
        while not done:
            p = policy_probs(pi, obs)[0]
            a = int(np.argmax(p))
            obs, r, done = env.step(a)
            total += r
        totals.append(total)
    return float(np.mean(totals))


def main():
    pi, scores = train()
    print("第 9 课 REINFORCE + CartPole")
    print("前 20 局平均杆立住步数:", round(float(np.mean(scores[:20])), 1))
    print("后 20 局平均杆立住步数:", round(moving_average(scores, 20), 1))
    print("贪婪评估平均步数:", round(evaluate(pi), 1))


if __name__ == "__main__":
    main()
