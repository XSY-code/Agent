"""第 9 课：普通 RNN 记住序列第一步，观察长序列困难。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import accuracy, cross_entropy, one_hot, softmax


def make_memory_task(n=180, length=8, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(0.0, 0.3, size=(n, length, 1))
    first = rng.choice([-1.0, 1.0], size=n)
    X[:, 0, 0] = first
    y = (first > 0).astype(int)
    return X, y


def init_rnn(hidden=16, seed=1):
    rng = np.random.default_rng(seed)
    return {
        "Wxh": rng.normal(0.0, 0.2, size=(1, hidden)),
        "Whh": rng.normal(0.0, 0.2, size=(hidden, hidden)),
        "bh": np.zeros(hidden),
        "Why": rng.normal(0.0, 0.2, size=(hidden, 2)),
        "by": np.zeros(2),
    }


def rnn_forward(X, params):
    n, t, _ = X.shape
    hidden = params["bh"].shape[0]
    h = np.zeros((n, hidden))
    hs = []
    for i in range(t):
        h = np.tanh(X[:, i, :] @ params["Wxh"] + h @ params["Whh"] + params["bh"])
        hs.append(h)
    logits = hs[-1] @ params["Why"] + params["by"]
    return logits, hs


def rnn_loss_grads(X, y, params):
    n, t, _ = X.shape
    logits, hs = rnn_forward(X, params)
    loss = cross_entropy(logits, y)
    dlogits = (softmax(logits) - one_hot(y, 2)) / n
    grads = {k: np.zeros_like(v) for k, v in params.items()}
    grads["Why"] = hs[-1].T @ dlogits
    grads["by"] = dlogits.sum(axis=0)
    dh = dlogits @ params["Why"].T
    h_prev = np.zeros_like(hs[0])
    for i in range(t - 1, -1, -1):
        h = hs[i]
        h_prev = hs[i - 1] if i > 0 else np.zeros_like(h)
        da = dh * (1.0 - h ** 2)
        grads["Wxh"] += X[:, i, :].T @ da
        grads["Whh"] += h_prev.T @ da
        grads["bh"] += da.sum(axis=0)
        dh = da @ params["Whh"].T
    return loss, grads, logits


def clip_grads(grads, max_norm=5.0):
    total = np.sqrt(sum(np.sum(g ** 2) for g in grads.values()))
    if total > max_norm:
        scale = max_norm / (total + 1e-8)
        for k in grads:
            grads[k] *= scale


def train(X, y, epochs=80, lr=0.1, hidden=16):
    params = init_rnn(hidden=hidden)
    history = []
    for _ in range(epochs):
        loss, grads, _ = rnn_loss_grads(X, y, params)
        history.append(loss)
        clip_grads(grads)
        for k in params:
            params[k] -= lr * grads[k]
    return params, history


def eval_length(length, epochs=80):
    X, y = make_memory_task(length=length, seed=length)
    n_train = int(0.75 * len(X))
    Xtr, ytr = X[:n_train], y[:n_train]
    Xte, yte = X[n_train:], y[n_train:]
    params, history = train(Xtr, ytr, epochs=epochs)
    pred = rnn_forward(Xte, params)[0].argmax(axis=1)
    return history[0], history[-1], accuracy(yte, pred)


def main():
    for length in [4, 10, 18]:
        first, last, acc = eval_length(length)
        print(f"长度 {length:2d}  初始损失 {first:.4f}  最终损失 {last:.4f}  测试准确率 {acc:.3f}")


if __name__ == "__main__":
    main()
