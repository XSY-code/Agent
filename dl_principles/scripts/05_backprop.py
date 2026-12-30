"""第 5 课：两层网络反向传播，并用数值梯度核对。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import accuracy, cross_entropy, he_init, one_hot, relu, softmax, train_test_split


def make_ring(n=320, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.uniform(-2.2, 2.2, size=(n, 2))
    r = np.sqrt(X[:, 0] ** 2 + X[:, 1] ** 2)
    y = ((r > 0.8) & (r < 1.7)).astype(int)
    return X, y


def init_params(d, hidden, n_class, seed=1):
    rng = np.random.default_rng(seed)
    return {
        "W1": he_init(rng, d, hidden),
        "b1": np.zeros(hidden),
        "W2": he_init(rng, hidden, n_class),
        "b2": np.zeros(n_class),
    }


def forward(X, params):
    z1 = X @ params["W1"] + params["b1"]
    h = relu(z1)
    logits = h @ params["W2"] + params["b2"]
    return z1, h, logits


def loss_and_grads(X, y, params):
    n = len(y)
    z1, h, logits = forward(X, params)
    p = softmax(logits)
    loss = cross_entropy(logits, y)
    dz2 = (p - one_hot(y, logits.shape[1])) / n
    grads = {
        "W2": h.T @ dz2,
        "b2": dz2.sum(axis=0),
    }
    dh = dz2 @ params["W2"].T
    dz1 = dh * (z1 > 0)
    grads["W1"] = X.T @ dz1
    grads["b1"] = dz1.sum(axis=0)
    return loss, grads, logits


def numerical_grad(X, y, params, name, eps=1e-5):
    grad = np.zeros_like(params[name])
    it = np.nditer(params[name], flags=["multi_index"], op_flags=["readwrite"])
    while not it.finished:
        idx = it.multi_index
        old = params[name][idx]
        params[name][idx] = old + eps
        loss_pos = cross_entropy(forward(X, params)[2], y)
        params[name][idx] = old - eps
        loss_neg = cross_entropy(forward(X, params)[2], y)
        params[name][idx] = old
        grad[idx] = (loss_pos - loss_neg) / (2 * eps)
        it.iternext()
    return grad


def relative_error(a, b):
    return float(np.max(np.abs(a - b) / (np.maximum(1e-8, np.abs(a) + np.abs(b)))))


def train(X, y, hidden=32, lr=0.4, epochs=600, seed=1):
    params = init_params(X.shape[1], hidden, int(y.max()) + 1, seed=seed)
    history = []
    for _ in range(epochs):
        loss, grads, _ = loss_and_grads(X, y, params)
        history.append(loss)
        for key in params:
            params[key] -= lr * grads[key]
    return params, history


def main():
    X, y = make_ring()
    Xtr, Xte, ytr, yte = train_test_split(X, y, seed=0)
    params = init_params(Xtr.shape[1], 8, 2, seed=1)
    _, grads, _ = loss_and_grads(Xtr[:16], ytr[:16], params)
    num_w1 = numerical_grad(Xtr[:16], ytr[:16], params, "W1")
    num_w2 = numerical_grad(Xtr[:16], ytr[:16], params, "W2")
    print("梯度检查")
    print(f"  W1 相对误差 {relative_error(grads['W1'], num_w1):.2e}")
    print(f"  W2 相对误差 {relative_error(grads['W2'], num_w2):.2e}")

    params, history = train(Xtr, ytr)
    pred = softmax(forward(Xte, params)[2]).argmax(axis=1)
    print("训练结果")
    print(f"  初始损失 {history[0]:.4f}  最终损失 {history[-1]:.4f}")
    print(f"  测试准确率 {accuracy(yte, pred):.3f}")


if __name__ == "__main__":
    main()
