"""第 6 课：Ridge 闭式解与 Lasso 近端梯度。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import add_bias, mse, standardize_apply, standardize_fit, train_test_split


def make_data(n=70, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 12))
    # 只有前两个特征真正有用，其余是噪声特征；样本少，便于观察过拟合
    y = 2.5 * X[:, 0] - 1.7 * X[:, 1] + rng.normal(0, 0.8, size=n)
    return X, y


def fit_ridge(X, y, lam=1.0):
    Xb = add_bias(X)
    d = Xb.shape[1]
    reg = lam * np.eye(d)
    reg[0, 0] = 0.0
    return np.linalg.solve(Xb.T @ Xb + len(X) * reg, Xb.T @ y)


def soft_threshold(w, thresh):
    return np.sign(w) * np.maximum(np.abs(w) - thresh, 0.0)


def fit_lasso(X, y, lam=0.1, lr=0.1, epochs=800):
    Xb = add_bias(X)
    w = np.zeros(Xb.shape[1])
    n = len(y)
    for _ in range(epochs):
        residual = Xb @ w - y
        grad = (2.0 / n) * (Xb.T @ residual)
        w = w - lr * grad
        # 偏置不做软阈值
        w[1:] = soft_threshold(w[1:], lr * lam)
    return w


def predict(X, w):
    return add_bias(X) @ w


def main():
    X, y = make_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, seed=3)
    mean, std = standardize_fit(X_train)
    X_train_s = standardize_apply(X_train, mean, std)
    X_test_s = standardize_apply(X_test, mean, std)

    print("第 6 课 正则化")
    for lam in (0.0, 0.1, 1.0, 10.0):
        w = fit_ridge(X_train_s, y_train, lam=lam)
        print(
            f"Ridge lambda={lam:<4}  权重L2={np.linalg.norm(w[1:]):.3f}  "
            f"测试MSE={mse(y_test, predict(X_test_s, w)):.3f}  "
            f"权重={np.round(w, 3)}"
        )

    w_lasso = fit_lasso(X_train_s, y_train, lam=0.15)
    print("Lasso 权重:", np.round(w_lasso, 3))
    print("Lasso 测试 MSE:", round(mse(y_test, predict(X_test_s, w_lasso)), 3))
    print("Lasso 近零权重个数:", int(np.sum(np.abs(w_lasso[1:]) < 1e-3)))


if __name__ == "__main__":
    main()
