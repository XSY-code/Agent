"""第 10 课：线性 SVM，铰链损失 + 次梯度下降。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import accuracy, standardize_apply, standardize_fit, train_test_split


def make_data(n=220, seed=0):
    rng = np.random.default_rng(seed)
    n0 = n // 2
    X0 = rng.normal(loc=[-1.2, -0.8], scale=0.55, size=(n0, 2))
    X1 = rng.normal(loc=[1.2, 0.9], scale=0.55, size=(n - n0, 2))
    X = np.vstack([X0, X1])
    y = np.array([-1] * n0 + [1] * (n - n0))
    idx = rng.permutation(n)
    return X[idx], y[idx]


def fit_linear_svm(X, y, lam=0.01, epochs=40, seed=0):
    rng = np.random.default_rng(seed)
    w = np.zeros(X.shape[1])
    b = 0.0
    t = 0
    n = len(y)
    for _ in range(epochs):
        for i in rng.permutation(n):
            t += 1
            eta = 1.0 / (lam * t)
            margin = y[i] * (X[i] @ w + b)
            w *= 1.0 - eta * lam
            if margin < 1.0:
                w += eta * y[i] * X[i]
                b += eta * y[i]
    return w, b


def main():
    X, y = make_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, seed=8)
    mean, std = standardize_fit(X_train)
    X_train_s = standardize_apply(X_train, mean, std)
    X_test_s = standardize_apply(X_test, mean, std)

    w, b = fit_linear_svm(X_train_s, y_train)
    train_pred = np.where(X_train_s @ w + b >= 0, 1, -1)
    test_pred = np.where(X_test_s @ w + b >= 0, 1, -1)
    margins = y_train * (X_train_s @ w + b)
    support_like = np.sum(margins < 1.0)

    print("第 10 课 线性 SVM")
    print("权重:", np.round(w, 3), "偏置:", round(float(b), 3))
    print("训练准确率:", round(accuracy(y_train, train_pred), 3))
    print("测试准确率:", round(accuracy(y_test, test_pred), 3))
    print("训练集中间隔小于 1 的点数:", int(support_like), "/", len(y_train))


if __name__ == "__main__":
    main()
