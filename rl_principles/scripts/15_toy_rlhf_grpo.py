"""第 15 课：玩具对齐。策略生成长度为 4 的 0/1 序列，奖励偏好更多的 1，并用 KL 拉住参考策略。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import softmax


def reward_fn(tokens):
    # 希望输出更多 1，但全 1 之外也给一点形状：连续两个 1 额外加分
    tokens = np.asarray(tokens)
    return float(tokens.sum() + 0.3 * np.sum(tokens[1:] * tokens[:-1]))


def generate(logits, rng, n=32, length=4):
    """logits 形状 (length, 2)，每位独立分类，便于把对齐问题写成最小策略梯度。"""
    probs = softmax(logits)
    seqs = np.zeros((n, length), dtype=int)
    logp = np.zeros(n)
    for t in range(length):
        seqs[:, t] = rng.choice(2, size=n, p=probs[t])
        logp += np.log(probs[t, seqs[:, t]] + 1e-8)
    return seqs, logp, probs


def seq_logprob(logits, seqs):
    probs = softmax(logits)
    n, length = seqs.shape
    logp = np.zeros(n)
    for t in range(length):
        logp += np.log(probs[t, seqs[:, t]] + 1e-8)
    return logp


def train_reinforce(steps=120, n=48, lr=0.15, beta=0.08, seed=0, group=False):
    rng = np.random.default_rng(seed)
    ref = np.zeros((4, 2))  # 参考策略：均匀
    logits = np.zeros((4, 2))
    history = []
    for _ in range(steps):
        seqs, logp, probs = generate(logits, rng, n=n)
        rewards = np.array([reward_fn(s) for s in seqs])
        ref_logp = seq_logprob(ref, seqs)
        kl = logp - ref_logp  # 采样近似的逐条 KL 贡献
        scored = rewards - beta * kl
        if group:
            # GRPO：同一组内减均值、除标准差，不训练价值网络
            adv = (scored - scored.mean()) / (scored.std() + 1e-6)
        else:
            adv = scored - scored.mean()
        # 对每位的 logit 做策略梯度
        grad = np.zeros_like(logits)
        for t in range(4):
            for k in range(2):
                mask = seqs[:, t] == k
                # d log pi / d logit_k = 1_{a=k} - p_k
                grad[t, k] = np.mean(adv * (mask.astype(float) - probs[t, k]))
        logits += lr * grad
        history.append(float(rewards.mean()))
    return logits, history


def main():
    print("第 15 课 玩具 RLHF / GRPO")
    print("随机策略平均奖励大约 2.0 左右（4 位里期望 2 个 1，再加一点连续奖励）。")
    logits_r, hist_r = train_reinforce(group=False)
    logits_g, hist_g = train_reinforce(group=True, seed=1)
    print("带 KL 的 REINFORCE  前 10 步平均奖励:", round(float(np.mean(hist_r[:10])), 3),
          "后 10 步:", round(float(np.mean(hist_r[-10:])), 3))
    print("GRPO 组内相对优势  前 10 步平均奖励:", round(float(np.mean(hist_g[:10])), 3),
          "后 10 步:", round(float(np.mean(hist_g[-10:])), 3))
    print("REINFORCE 后每位 P(输出1):", np.round(softmax(logits_r)[:, 1], 3))
    print("GRPO 后每位 P(输出1):", np.round(softmax(logits_g)[:, 1], 3))
    print("KL 系数 beta 把策略拉向参考分布，避免为了刷奖励把概率推到极端。")


if __name__ == "__main__":
    main()
