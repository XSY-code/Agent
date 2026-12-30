"""第 4 课：线性回归。正规方程与梯度下降对照。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import add_bias, mse, r2_score, standardize_apply, standardize_fit, train_test_split


def make_data(n=200, seed=0):
    rng = np.random.default_rng(seed)
    area = rng.uniform(40, 160, size=n)
    rooms = rng.integers(1, 6, size=n).astype(float)
    dist = rng.uniform(0.2, 12.0, size=n)
    noise = rng.normal(0, 8.0, size=n)
    price = 1.8 * area + 12.0 * rooms - 3.5 * dist + 30.0 + noise
    X = np.c_[area, rooms, dist]
    return X, price


def fit_normal(X, y):
    Xb = add_bias(X)
    return np.linalg.pinv(Xb.T @ Xb) @ Xb.T @ y


def fit_gd(X, y, lr=0.1, epochs=800):
    Xb = add_bias(X)
    w = np.zeros(Xb.shape[1])
    n = len(y)
    history = []
    for _ in range(epochs):
        residual = Xb @ w - y
        grad = (2.0 / n) * (Xb.T @ residual)
        w -= lr * grad
        history.append(mse(y, Xb @ w))
    return w, history


def predict(X, w):
    return add_bias(X) @ w


def main():
    X, y = make_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, seed=1)
    mean, std = standardize_fit(X_train)
    X_train_s = standardize_apply(X_train, mean, std)
    X_test_s = standardize_apply(X_test, mean, std)

    w_normal = fit_normal(X_train_s, y_train)
    w_gd, history = fit_gd(X_train_s, y_train)

    print("第 4 课 线性回归")
    print("正规方程权重 [bias, area, rooms, dist]:", np.round(w_normal, 3))
    print("梯度下降权重 [bias, area, rooms, dist]:", np.round(w_gd, 3))
    print("梯度下降初始/最终训练 MSE:", round(history[0], 3), round(history[-1], 3))
    print("测试 MSE / R^2 (正规方程):", round(mse(y_test, predict(X_test_s, w_normal)), 3), round(r2_score(y_test, predict(X_test_s, w_normal)), 3))
    print("测试 MSE / R^2 (梯度下降):", round(mse(y_test, predict(X_test_s, w_gd)), 3), round(r2_score(y_test, predict(X_test_s, w_gd)), 3))
    print("两种解的权重最大绝对差:", round(float(np.max(np.abs(w_normal - w_gd))), 4))


if __name__ == "__main__":
    main()
