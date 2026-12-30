"""第 11 课：缩放点积注意力，以及注意力池化对照。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import accuracy, cross_entropy, one_hot, softmax, train_test_split


def attention(Q, K, V, mask=None):
    dk = Q.shape[-1]
    scores = Q @ K.T / np.sqrt(dk)
    if mask is not None:
        scores = np.where(mask, scores, -1e9)
    weights = softmax(scores)
    return weights @ V, weights


def make_marker_task(n=240, length=7, dim=4, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(0.0, 0.4, size=(n, length, dim))
    y = rng.integers(0, 2, size=n)
    marker = np.array([2.0, -2.0, 2.0, -2.0])
    for i in range(n):
        if y[i] == 1:
            pos = int(rng.integers(0, length))
            X[i, pos] = marker + rng.normal(0.0, 0.1, size=dim)
    return X, y


def train_pool(X, y, mode="mean", epochs=200, lr=0.2, seed=1):
    rng = np.random.default_rng(seed)
    dim = X.shape[-1]
    Wq = rng.normal(0.0, 0.3, size=(dim, dim))
    Wk = rng.normal(0.0, 0.3, size=(dim, dim))
    Wv = rng.normal(0.0, 0.3, size=(dim, dim))
    Wcls = rng.normal(0.0, 0.3, size=(dim, 2))
    bcls = np.zeros(2)
    query = rng.normal(0.0, 0.3, size=(dim,))
    n = len(y)
    for _ in range(epochs):
        pooled = []
        caches = []
        for i in range(n):
            if mode == "mean":
                pooled.append(X[i].mean(axis=0))
                caches.append(None)
            else:
                q = query @ Wq
                K = X[i] @ Wk
                V = X[i] @ Wv
                out, weights = attention(q[None, :], K, V)
                pooled.append(out[0])
                caches.append((X[i], q, K, V, weights))
        pooled = np.stack(pooled)
        logits = pooled @ Wcls + bcls
        dlogits = (softmax(logits) - one_hot(y, 2)) / n
        dWcls = pooled.T @ dlogits
        dbcls = dlogits.sum(axis=0)
        dpooled = dlogits @ Wcls.T
        Wcls -= lr * dWcls
        bcls -= lr * dbcls
        if mode == "attn":
            dWq = np.zeros_like(Wq)
            dWk = np.zeros_like(Wk)
            dWv = np.zeros_like(Wv)
            dquery = np.zeros_like(query)
            for i in range(n):
                Xi, q, K, V, weights = caches[i]
                dout = dpooled[i]
                dweights = V @ dout
                dV = weights.T @ dout[None, :]
                # softmax Jacobian for a single row
                w = weights[0]
                dscores = w * (dweights - np.sum(w * dweights))
                dscores = dscores / np.sqrt(K.shape[1])
                dq = dscores @ K
                dK = dscores[:, None] * q
                dWv += Xi.T @ dV
                dWk += Xi.T @ dK
                dWq += np.outer(query, dq)
                dquery += dq @ Wq.T
            Wq -= lr * dWq
            Wk -= lr * dWk
            Wv -= lr * dWv
            query -= lr * dquery
    return {
        "mode": mode,
        "Wq": Wq,
        "Wk": Wk,
        "Wv": Wv,
        "Wcls": Wcls,
        "bcls": bcls,
        "query": query,
    }


def predict_pool(X, params):
    pooled = []
    last_weights = None
    for i in range(len(X)):
        if params["mode"] == "mean":
            pooled.append(X[i].mean(axis=0))
        else:
            q = params["query"] @ params["Wq"]
            K = X[i] @ params["Wk"]
            V = X[i] @ params["Wv"]
            out, weights = attention(q[None, :], K, V)
            pooled.append(out[0])
            last_weights = weights
    logits = np.stack(pooled) @ params["Wcls"] + params["bcls"]
    return logits.argmax(axis=1), last_weights


def main():
    Q = np.array([[1.0, 0.0], [0.0, 1.0]])
    K = np.array([[1.0, 0.0], [0.5, 0.5], [0.0, 1.0]])
    V = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
    out, weights = attention(Q, K, V)
    print("示例注意力权重（每行和为 1）")
    print(np.round(weights, 3))
    print("行和", np.round(weights.sum(axis=1), 3))
    print("输出")
    print(np.round(out, 3))

    X, y = make_marker_task()
    Xtr, Xte, ytr, yte = train_test_split(X, y, seed=0)
    mean_params = train_pool(Xtr, ytr, mode="mean")
    attn_params = train_pool(Xtr, ytr, mode="attn")
    mean_pred, _ = predict_pool(Xte, mean_params)
    attn_pred, attn_w = predict_pool(Xte, attn_params)
    print(f"平均池化测试准确率 {accuracy(yte, mean_pred):.3f}")
    print(f"注意力池化测试准确率 {accuracy(yte, attn_pred):.3f}")
    if attn_w is not None:
        print("最后一个测试样本的注意力权重", np.round(attn_w.ravel(), 3))


if __name__ == "__main__":
    main()
