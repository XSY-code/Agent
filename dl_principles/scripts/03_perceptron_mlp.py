"""第 3 课：感知机与两层 MLP 前向 / 训练对照。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import accuracy, he_init, relu, sigmoid, train_test_split


def make_linear(n=200, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 2))
    y = (X[:, 0] + 0.6 * X[:, 1] > 0).astype(float)
    return X, y


def make_ring(n=300, seed=1):
    rng = np.random.default_rng(seed)
    X = rng.uniform(-2.2, 2.2, size=(n, 2))
    r = np.sqrt(X[:, 0] ** 2 + X[:, 1] ** 2)
    y = ((r > 0.8) & (r < 1.7)).astype(float)
    return X, y


def fit_perceptron(X, y, lr=0.1, epochs=30):
    w = np.zeros(X.shape[1])
    b = 0.0
    for _ in range(epochs):
        y_hat = ((X @ w + b) >= 0).astype(float)
        err = y - y_hat
        w += lr * (err[:, None] * X).sum(axis=0)
        b += lr * err.sum()
    return w, b


def predict_perceptron(X, w, b):
    return ((X @ w + b) >= 0).astype(float)


def fit_linear(X, y, lr=0.2, epochs=400):
    w = np.zeros((X.shape[1], 1))
    b = np.zeros(1)
    y_col = y.reshape(-1, 1)
    n = len(y)
    for _ in range(epochs):
        p = sigmoid(X @ w + b)
        dz = (p - y_col) / n
        w -= lr * (X.T @ dz)
        b -= lr * dz.sum(axis=0)
    return w, b


def predict_linear(X, w, b):
    return (sigmoid(X @ w + b).ravel() >= 0.5).astype(float)


def fit_mlp(X, y, hidden=32, lr=0.3, epochs=800, seed=2):
    rng = np.random.default_rng(seed)
    params = {
        "W1": he_init(rng, X.shape[1], hidden),
        "b1": np.zeros(hidden),
        "W2": he_init(rng, hidden, 1),
        "b2": np.zeros(1),
    }
    y_col = y.reshape(-1, 1)
    n = len(y)
    for _ in range(epochs):
        z1 = X @ params["W1"] + params["b1"]
        h = relu(z1)
        p = sigmoid(h @ params["W2"] + params["b2"])
        dz2 = (p - y_col) / n
        dW2 = h.T @ dz2
        db2 = dz2.sum(axis=0)
        dz1 = (dz2 @ params["W2"].T) * (z1 > 0)
        params["W1"] -= lr * (X.T @ dz1)
        params["b1"] -= lr * dz1.sum(axis=0)
        params["W2"] -= lr * dW2
        params["b2"] -= lr * db2
    return params


def predict_mlp(X, params):
    h = relu(X @ params["W1"] + params["b1"])
    p = sigmoid(h @ params["W2"] + params["b2"]).ravel()
    return (p >= 0.5).astype(float)


def main():
    X, y = make_linear()
    Xtr, Xte, ytr, yte = train_test_split(X, y, seed=0)
    w, b = fit_perceptron(Xtr, ytr)
    print("感知机 线性可分数据")
    print(f"  训练准确率 {accuracy(ytr, predict_perceptron(Xtr, w, b)):.3f}")
    print(f"  测试准确率 {accuracy(yte, predict_perceptron(Xte, w, b)):.3f}")

    X, y = make_ring()
    Xtr, Xte, ytr, yte = train_test_split(X, y, seed=1)
    w, b = fit_linear(Xtr, ytr)
    mlp = fit_mlp(Xtr, ytr)
    print("环形非线性数据")
    print(f"  线性分类器测试准确率 {accuracy(yte, predict_linear(Xte, w, b)):.3f}")
    print(f"  两层 MLP 测试准确率 {accuracy(yte, predict_mlp(Xte, mlp)):.3f}")


if __name__ == "__main__":
    main()
