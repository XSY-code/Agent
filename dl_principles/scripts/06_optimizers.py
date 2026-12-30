"""第 6 课：SGD、Momentum、Adam 对照。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import accuracy, cross_entropy, he_init, one_hot, relu, softmax, train_test_split


def make_data(n=280, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 4))
    y = ((X[:, 0] * X[:, 1] + 0.3 * X[:, 2] - 0.2 * X[:, 3]) > 0).astype(int)
    return X, y


def init_params(seed=1):
    rng = np.random.default_rng(seed)
    return {
        "W1": he_init(rng, 4, 16),
        "b1": np.zeros(16),
        "W2": he_init(rng, 16, 2),
        "b2": np.zeros(2),
    }


def grads_of(X, y, params):
    z1 = X @ params["W1"] + params["b1"]
    h = relu(z1)
    logits = h @ params["W2"] + params["b2"]
    p = softmax(logits)
    n = len(y)
    dz2 = (p - one_hot(y, 2)) / n
    dz1 = (dz2 @ params["W2"].T) * (z1 > 0)
    grads = {
        "W2": h.T @ dz2,
        "b2": dz2.sum(axis=0),
        "W1": X.T @ dz1,
        "b1": dz1.sum(axis=0),
    }
    return cross_entropy(logits, y), grads, logits


class SGD:
    def __init__(self, lr=0.1):
        self.lr = lr

    def step(self, params, grads):
        for k in params:
            params[k] -= self.lr * grads[k]


class Momentum:
    def __init__(self, lr=0.1, mu=0.9):
        self.lr = lr
        self.mu = mu
        self.v = None

    def step(self, params, grads):
        if self.v is None:
            self.v = {k: np.zeros_like(params[k]) for k in params}
        for k in params:
            self.v[k] = self.mu * self.v[k] + grads[k]
            params[k] -= self.lr * self.v[k]


class Adam:
    def __init__(self, lr=0.05, beta1=0.9, beta2=0.999, eps=1e-8):
        self.lr = lr
        self.beta1 = beta1
        self.beta2 = beta2
        self.eps = eps
        self.m = None
        self.v = None
        self.t = 0

    def step(self, params, grads):
        if self.m is None:
            self.m = {k: np.zeros_like(params[k]) for k in params}
            self.v = {k: np.zeros_like(params[k]) for k in params}
        self.t += 1
        for k in params:
            self.m[k] = self.beta1 * self.m[k] + (1 - self.beta1) * grads[k]
            self.v[k] = self.beta2 * self.v[k] + (1 - self.beta2) * (grads[k] ** 2)
            m_hat = self.m[k] / (1 - self.beta1 ** self.t)
            v_hat = self.v[k] / (1 - self.beta2 ** self.t)
            params[k] -= self.lr * m_hat / (np.sqrt(v_hat) + self.eps)


def train(X, y, optimizer, epochs=250):
    params = init_params()
    history = []
    for _ in range(epochs):
        loss, grads, _ = grads_of(X, y, params)
        history.append(loss)
        optimizer.step(params, grads)
    return params, history


def main():
    X, y = make_data()
    Xtr, Xte, ytr, yte = train_test_split(X, y, seed=0)
    setups = [
        ("SGD", SGD(lr=0.15)),
        ("Momentum", Momentum(lr=0.08, mu=0.9)),
        ("Adam", Adam(lr=0.05)),
    ]
    for name, opt in setups:
        params, history = train(Xtr, ytr, opt)
        pred = softmax(relu(Xte @ params["W1"] + params["b1"]) @ params["W2"] + params["b2"]).argmax(axis=1)
        print(f"{name:9s}  初始损失 {history[0]:.4f}  最终损失 {history[-1]:.4f}  测试准确率 {accuracy(yte, pred):.3f}")


if __name__ == "__main__":
    main()
