"""第 11 课：裁剪目标的 PPO，环境为 CartPole。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import MLP, CartPole, moving_average, softmax


def gae(rewards, values, last_v, gamma=0.99, lam=0.95):
    T = len(rewards)
    adv = np.zeros(T)
    last = 0.0
    for t in reversed(range(T)):
        v_next = last_v if t == T - 1 else values[t + 1]
        delta = rewards[t] + gamma * v_next - values[t]
        last = delta + gamma * lam * last
        adv[t] = last
    return adv, adv + values


def collect_episode(env, actor, critic, rng):
    obs = env.reset()
    O, A, R, logp, V = [], [], [], [], []
    done = False
    while not done:
        p = softmax(actor.forward(obs))[0]
        a = int(rng.choice(len(p), p=p))
        v = float(critic.forward(obs)[0, 0])
        nobs, r, done = env.step(a)
        O.append(obs)
        A.append(a)
        R.append(r)
        logp.append(np.log(p[a] + 1e-8))
        V.append(v)
        obs = nobs
    last_v = 0.0 if done else float(critic.forward(obs)[0, 0])
    return np.array(O), np.array(A), np.array(R), np.array(logp), np.array(V), last_v


def ppo_update(actor, critic, O, A, old_logp, adv, ret, clip=0.2, epochs=8, lr_pi=0.008, lr_v=0.02):
    adv = (adv - adv.mean()) / (adv.std() + 1e-6)
    n = len(A)
    for _ in range(epochs):
        logits = actor.forward(O)
        p = softmax(logits)
        logp = np.log(p[np.arange(n), A] + 1e-8)
        ratio = np.exp(logp - old_logp)
        unclipped = ratio * adv
        clipped = np.clip(ratio, 1 - clip, 1 + clip) * adv
        # 对每个样本，若 clip 分支更小，则该样本在 clip 区间外且对目标无梯度
        use_unclipped = unclipped <= clipped
        # d log pi / d logit = onehot wait: grad of log pi_a is (onehot_a - p)
        # 我们做梯度上升，所以损失方向取负。实现里对 logit 的 dout 按梯度下降写。
        coeff = np.where(use_unclipped, ratio * adv, 0.0)
        dout = p.copy()
        dout[np.arange(n), A] -= 1.0
        # 上升 logpi * coeff  => 下降 -coeff * logpi，dout 乘 -coeff
        dout *= coeff.reshape(-1, 1) / n
        gW, gb = actor.backward(dout)
        actor.apply_grads(gW, gb, lr_pi)

        v_pred = critic.forward(O)
        dout_v = (2.0 / n) * (v_pred - ret.reshape(-1, 1))
        gW, gb = critic.backward(dout_v)
        critic.apply_grads(gW, gb, lr_v)


def train(episodes=350, seed=0):
    env = CartPole(seed=seed)
    rng = np.random.default_rng(seed)
    actor = MLP([4, 64, 2], seed=seed)
    critic = MLP([4, 64, 1], seed=seed + 1)
    scores = []
    for _ in range(episodes):
        O, A, R, logp, V, last_v = collect_episode(env, actor, critic, rng)
        adv, ret = gae(R, V, last_v)
        ppo_update(actor, critic, O, A, logp, adv, ret)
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
    print("第 11 课 PPO + CartPole")
    print("前 20 局平均步数:", round(float(np.mean(scores[:20])), 1))
    print("后 20 局平均步数:", round(moving_average(scores, 20), 1))
    print("贪婪评估平均步数:", round(evaluate(actor), 1))


if __name__ == "__main__":
    main()
