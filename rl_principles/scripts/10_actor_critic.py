"""第 10 课：Actor-Critic 与 GAE，环境为 CartPole。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import MLP, CartPole, moving_average, softmax


def gae(rewards, values, gamma=0.99, lam=0.95):
    T = len(rewards)
    adv = np.zeros(T)
    last = 0.0
    for t in reversed(range(T)):
        v_next = 0.0 if t == T - 1 else values[t + 1]
        delta = rewards[t] + gamma * v_next - values[t]
        last = delta + gamma * lam * last
        adv[t] = last
    returns = adv + values
    return adv, returns


def train(episodes=500, gamma=0.99, lr_pi=0.01, lr_v=0.02, seed=0):
    env = CartPole(seed=seed)
    rng = np.random.default_rng(seed)
    actor = MLP([4, 64, 2], seed=seed)
    critic = MLP([4, 64, 1], seed=seed + 1)
    scores = []
    for _ in range(episodes):
        obs = env.reset()
        O, A, R, V = [], [], [], []
        done = False
        while not done:
            p = softmax(actor.forward(obs))[0]
            a = int(rng.choice(2, p=p))
            v = float(critic.forward(obs)[0, 0])
            nobs, r, done = env.step(a)
            O.append(obs)
            A.append(a)
            R.append(r)
            V.append(v)
            obs = nobs
        O = np.array(O)
        A = np.array(A)
        R = np.array(R)
        V = np.array(V)
        adv, ret = gae(R, V, gamma=gamma)
        adv = (adv - adv.mean()) / (adv.std() + 1e-6)

        # critic: MSE(V, return)
        v_pred = critic.forward(O)
        dout_v = (2.0 / len(O)) * (v_pred - ret.reshape(-1, 1))
        gW, gb = critic.backward(dout_v)
        critic.apply_grads(gW, gb, lr_v)

        # actor
        logits = actor.forward(O)
        p = softmax(logits)
        dout = p.copy()
        dout[np.arange(len(A)), A] -= 1.0
        dout *= adv.reshape(-1, 1) / len(A)
        gW, gb = actor.backward(dout)
        actor.apply_grads(gW, gb, lr_pi)
        scores.append(float(R.sum()))
    return actor, scores


def evaluate(actor, n=20, seed=1):
    env = CartPole(seed=seed)
    totals = []
    for _ in range(n):
        obs = env.reset()
        total = 0.0
        done = False
        while not done:
            a = int(np.argmax(softmax(actor.forward(obs))[0]))
            obs, r, done = env.step(a)
            total += r
        totals.append(total)
    return float(np.mean(totals))


def main():
    actor, scores = train()
    print("第 10 课 Actor-Critic + GAE + CartPole")
    print("前 20 局平均步数:", round(float(np.mean(scores[:20])), 1))
    print("后 20 局平均步数:", round(moving_average(scores, 20), 1))
    print("贪婪评估平均步数:", round(evaluate(actor), 1))


if __name__ == "__main__":
    main()
