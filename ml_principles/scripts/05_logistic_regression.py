"""第 5 课：逻辑回归。二元交叉熵 + 梯度下降。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import accuracy, add_bias, sigmoid, standardize_apply, standardize_fit, train_test_split


def make_data(n=240, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 2))
    logits = 1.4 * X[:, 0] - 1.1 * X[:, 1] - 0.2
    p = 1.0 / (1.0 + np.exp(-logits))
    y = (rng.random(n) < p).astype(float)
    return X, y


def binary_cross_entropy(y, p):
    p = np.clip(p, 1e-8, 1 - 1e-8)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def fit_logistic(X, y, lr=0.3, epochs=600):
    Xb = add_bias(X)
    w = np.zeros(Xb.shape[1])
    n = len(y)
    history = []
    for _ in range(epochs):
        p = sigmoid(Xb @ w)
        grad = Xb.T @ (p - y) / n
        w -= lr * grad
        history.append(binary_cross_entropy(y, p))
    return w, history


def predict_proba(X, w):
    return sigmoid(add_bias(X) @ w)


def main():
    X, y = make_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, seed=2)
    mean, std = standardize_fit(X_train)
    X_train_s = standardize_apply(X_train, mean, std)
    X_test_s = standardize_apply(X_test, mean, std)

    w, history = fit_logistic(X_train_s, y_train)
    train_pred = (predict_proba(X_train_s, w) >= 0.5).astype(float)
    test_pred = (predict_proba(X_test_s, w) >= 0.5).astype(float)

    print("第 5 课 逻辑回归")
    print("权重 [bias, x1, x2]:", np.round(w, 3))
    print("初始/最终训练交叉熵:", round(history[0], 4), round(history[-1], 4))
    print("训练准确率:", round(accuracy(y_train, train_pred), 3))
    print("测试准确率:", round(accuracy(y_test, test_pred), 3))


if __name__ == "__main__":
    main()
