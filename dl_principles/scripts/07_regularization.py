"""第 7 课：L2、Dropout、BatchNorm 对照。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import accuracy, he_init, one_hot, relu, softmax, train_test_split


def make_data(n=70, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.uniform(-2.2, 2.2, size=(n, 2))
    r = np.sqrt(X[:, 0] ** 2 + X[:, 1] ** 2)
    y = ((r > 0.8) & (r < 1.7)).astype(int)
    return X, y


def bn_forward(X, gamma, beta, eps=1e-5):
    mu = X.mean(axis=0)
    var = X.var(axis=0)
    std = np.sqrt(var + eps)
    xhat = (X - mu) / std
    out = gamma * xhat + beta
    cache = (X, xhat, mu, var, std, gamma, eps)
    return out, cache


def bn_backward(dout, cache):
    X, xhat, mu, var, std, gamma, eps = cache
    n = X.shape[0]
    dgamma = (dout * xhat).sum(axis=0)
    dbeta = dout.sum(axis=0)
    dxhat = dout * gamma
    dvar = np.sum(dxhat * (X - mu) * (-0.5) * (var + eps) ** (-1.5), axis=0)
    dmu = np.sum(dxhat * (-1.0 / std), axis=0) + dvar * np.mean(-2.0 * (X - mu), axis=0)
    dx = dxhat / std + dvar * 2.0 * (X - mu) / n + dmu / n
    return dx, dgamma, dbeta


def train(X, y, Xva, yva, mode="plain", hidden=96, lr=0.3, epochs=900, seed=3):
    rng = np.random.default_rng(seed)
    params = {
        "W1": he_init(rng, X.shape[1], hidden),
        "b1": np.zeros(hidden),
        "W2": he_init(rng, hidden, 2),
        "b2": np.zeros(2),
        "gamma": np.ones(hidden),
        "beta": np.zeros(hidden),
    }
    n = len(y)
    drop_p = 0.5
    l2 = 0.02 if mode == "l2" else 0.0
    running_mu = np.zeros(hidden)
    running_var = np.ones(hidden)
    for _ in range(epochs):
        z1 = X @ params["W1"] + params["b1"]
        if mode == "bn":
            mu = z1.mean(axis=0)
            var = z1.var(axis=0)
            running_mu = 0.9 * running_mu + 0.1 * mu
            running_var = 0.9 * running_var + 0.1 * var
            z1, bn_cache = bn_forward(z1, params["gamma"], params["beta"])
        h = relu(z1)
        mask = None
        if mode == "dropout":
            mask = (rng.random(h.shape) > drop_p).astype(float)
            h = h * mask / (1.0 - drop_p)
        logits = h @ params["W2"] + params["b2"]
        p = softmax(logits)
        dz2 = (p - one_hot(y, 2)) / n
        dW2 = h.T @ dz2 + l2 * params["W2"]
        db2 = dz2.sum(axis=0)
        dh = dz2 @ params["W2"].T
        if mode == "dropout":
            dh = dh * mask / (1.0 - drop_p)
        dz1 = dh * (z1 > 0)
        if mode == "bn":
            dz1, dgamma, dbeta = bn_backward(dz1, bn_cache)
            params["gamma"] -= lr * dgamma
            params["beta"] -= lr * dbeta
        params["W2"] -= lr * dW2
        params["b2"] -= lr * db2
        params["W1"] -= lr * (X.T @ dz1 + l2 * params["W1"])
        params["b1"] -= lr * dz1.sum(axis=0)

    def predict(Xin):
        z1 = Xin @ params["W1"] + params["b1"]
        if mode == "bn":
            z1 = params["gamma"] * (z1 - running_mu) / np.sqrt(running_var + 1e-5) + params["beta"]
        h = relu(z1)
        logits = h @ params["W2"] + params["b2"]
        return softmax(logits).argmax(axis=1)

    return accuracy(y, predict(X)), accuracy(yva, predict(Xva))


def main():
    X, y = make_data()
    Xtr, Xva, ytr, yva = train_test_split(X, y, test_ratio=0.4, seed=2)
    for mode in ["plain", "l2", "dropout", "bn"]:
        tr, va = train(Xtr, ytr, Xva, yva, mode=mode)
        print(f"{mode:8s}  训练准确率 {tr:.3f}  验证准确率 {va:.3f}")


if __name__ == "__main__":
    main()
