"""第 14 课：两层 MLP，手写前向与反向传播。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import accuracy, sigmoid, standardize_apply, standardize_fit, train_test_split


def make_data(n=300, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.uniform(-2.2, 2.2, size=(n, 2))
    # 环形：半径在中间的点为正类，线性模型很难分开
    r = np.sqrt(X[:, 0] ** 2 + X[:, 1] ** 2)
    y = ((r > 0.8) & (r < 1.7)).astype(float)
    return X, y


def init_params(d, hidden, seed=1):
    rng = np.random.default_rng(seed)
    W1 = rng.normal(0, np.sqrt(2 / d), size=(d, hidden))
    b1 = np.zeros(hidden)
    W2 = rng.normal(0, np.sqrt(2 / hidden), size=(hidden, 1))
    b2 = np.zeros(1)
    return W1, b1, W2, b2


def forward(X, W1, b1, W2, b2):
    z1 = X @ W1 + b1
    h = np.maximum(z1, 0.0)
    z2 = h @ W2 + b2
    p = sigmoid(z2)
    return z1, h, z2, p


def bce(y, p):
    p = np.clip(p, 1e-8, 1 - 1e-8)
    y = y.reshape(-1, 1)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def train(X, y, hidden=32, lr=0.3, epochs=2500, seed=1):
    W1, b1, W2, b2 = init_params(X.shape[1], hidden, seed=seed)
    y_col = y.reshape(-1, 1)
    n = len(y)
    history = []
    for _ in range(epochs):
        z1, h, z2, p = forward(X, W1, b1, W2, b2)
        history.append(bce(y, p))
        dz2 = (p - y_col) / n
        dW2 = h.T @ dz2
        db2 = dz2.sum(axis=0)
        dh = dz2 @ W2.T
        dz1 = dh * (z1 > 0)
        dW1 = X.T @ dz1
        db1 = dz1.sum(axis=0)
        W1 -= lr * dW1
        b1 -= lr * db1
        W2 -= lr * dW2
        b2 -= lr * db2
    return (W1, b1, W2, b2), history


def predict(X, params):
    W1, b1, W2, b2 = params
    p = forward(X, W1, b1, W2, b2)[-1].ravel()
    return (p >= 0.5).astype(float)


def main():
    X, y = make_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, seed=9)
    mean, std = standardize_fit(X_train)
    X_train_s = standardize_apply(X_train, mean, std)
    X_test_s = standardize_apply(X_test, mean, std)

    params, history = train(X_train_s, y_train)
    print("第 14 课 两层 MLP")
    print("初始/最终训练交叉熵:", round(history[0], 4), round(history[-1], 4))
    print("训练准确率:", round(accuracy(y_train, predict(X_train_s, params)), 3))
    print("测试准确率:", round(accuracy(y_test, predict(X_test_s, params)), 3))


if __name__ == "__main__":
    main()
