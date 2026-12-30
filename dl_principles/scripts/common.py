"""教程脚本共用的激活、损失与数据函数。只用 NumPy。"""

from __future__ import annotations

import numpy as np


def train_test_split(X, y, test_ratio=0.25, seed=0):
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(X))
    n_test = max(1, int(len(X) * test_ratio))
    test_idx, train_idx = idx[:n_test], idx[n_test:]
    return X[train_idx], X[test_idx], y[train_idx], y[test_idx]


def standardize_fit(X):
    mean = X.mean(axis=0)
    std = X.std(axis=0)
    std = np.where(std < 1e-8, 1.0, std)
    return mean, std


def standardize_apply(X, mean, std):
    return (X - mean) / std


def accuracy(y_true, y_pred):
    return float(np.mean(y_true == y_pred))


def mse(y_true, y_pred):
    return float(np.mean((y_true - y_pred) ** 2))


def sigmoid(z):
    z = np.clip(z, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-z))


def relu(z):
    return np.maximum(z, 0.0)


def softmax(z):
    z = np.asarray(z, dtype=float)
    if z.ndim == 1:
        z = z - z.max()
        e = np.exp(z)
        return e / e.sum()
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def one_hot(y, n_class):
    y = np.asarray(y, dtype=int)
    out = np.zeros((len(y), n_class))
    out[np.arange(len(y)), y] = 1.0
    return out


def cross_entropy(logits, y):
    log_z = logits - logits.max(axis=1, keepdims=True)
    log_z = log_z - np.log(np.exp(log_z).sum(axis=1, keepdims=True))
    return float(-log_z[np.arange(len(y)), y].mean())


def he_init(rng, n_in, n_out):
    return rng.normal(0.0, np.sqrt(2.0 / n_in), size=(n_in, n_out))
