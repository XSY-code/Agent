"""第 8 课：用 im2col 实现最小 CNN，并对照线性基线。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import accuracy, cross_entropy, he_init, one_hot, relu, softmax, train_test_split


def make_images(n=300, size=8, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(0.0, 0.2, size=(n, 1, size, size))
    y = rng.integers(0, 2, size=n)
    for i in range(n):
        # 两类都点亮 4 个像素：一类成 2×2 块，一类随机分散
        if y[i] == 0:
            r = int(rng.integers(0, size - 1))
            c = int(rng.integers(0, size - 1))
            X[i, 0, r : r + 2, c : c + 2] += 1.6
        else:
            idx = rng.choice(size * size, size=4, replace=False)
            for k in idx:
                X[i, 0, k // size, k % size] += 1.6
    return X, y


def im2col(X, kh, kw, stride=1, pad=0):
    n, c, h, w = X.shape
    if pad:
        X = np.pad(X, ((0, 0), (0, 0), (pad, pad), (pad, pad)))
        h, w = h + 2 * pad, w + 2 * pad
    out_h = (h - kh) // stride + 1
    out_w = (w - kw) // stride + 1
    cols = np.zeros((n, c, kh, kw, out_h, out_w))
    for i in range(kh):
        for j in range(kw):
            cols[:, :, i, j, :, :] = X[:, :, i : i + stride * out_h : stride, j : j + stride * out_w : stride]
    cols = cols.transpose(0, 4, 5, 1, 2, 3).reshape(n * out_h * out_w, c * kh * kw)
    return cols, out_h, out_w


def col2im(dcols, X_shape, kh, kw, stride, pad, out_h, out_w):
    n, c, h, w = X_shape
    h_pad, w_pad = h + 2 * pad, w + 2 * pad
    dcols = dcols.reshape(n, out_h, out_w, c, kh, kw).transpose(0, 3, 4, 5, 1, 2)
    dx = np.zeros((n, c, h_pad, w_pad))
    for i in range(kh):
        for j in range(kw):
            dx[:, :, i : i + stride * out_h : stride, j : j + stride * out_w : stride] += dcols[:, :, i, j, :, :]
    if pad:
        return dx[:, :, pad:-pad, pad:-pad]
    return dx


def conv_forward(X, W, b, stride=1, pad=1):
    n, _, _, _ = X.shape
    f, c, kh, kw = W.shape
    cols, out_h, out_w = im2col(X, kh, kw, stride, pad)
    Wflat = W.reshape(f, -1)
    out = cols @ Wflat.T + b
    out = out.reshape(n, out_h, out_w, f).transpose(0, 3, 1, 2)
    cache = (X, W, cols, stride, pad, out_h, out_w)
    return out, cache


def conv_backward(dout, cache):
    X, W, cols, stride, pad, out_h, out_w = cache
    f = W.shape[0]
    dout_flat = dout.transpose(0, 2, 3, 1).reshape(-1, f)
    dW = (dout_flat.T @ cols).reshape(W.shape)
    db = dout_flat.sum(axis=0)
    dcols = dout_flat @ W.reshape(f, -1)
    dX = col2im(dcols, X.shape, W.shape[2], W.shape[3], stride, pad, out_h, out_w)
    return dX, dW, db


def maxpool_forward(X, size=2, stride=2):
    n, c, h, w = X.shape
    out_h = (h - size) // stride + 1
    out_w = (w - size) // stride + 1
    out = np.zeros((n, c, out_h, out_w))
    argmax = np.zeros((n, c, out_h, out_w, 2), dtype=int)
    for i in range(out_h):
        for j in range(out_w):
            window = X[:, :, i * stride : i * stride + size, j * stride : j * stride + size]
            flat = window.reshape(n, c, -1)
            idx = flat.argmax(axis=2)
            out[:, :, i, j] = flat.max(axis=2)
            argmax[:, :, i, j, 0] = idx // size
            argmax[:, :, i, j, 1] = idx % size
    return out, (X.shape, argmax, size, stride)


def maxpool_backward(dout, cache):
    X_shape, argmax, size, stride = cache
    dX = np.zeros(X_shape)
    n, c, out_h, out_w = dout.shape
    for i in range(out_h):
        for j in range(out_w):
            di = argmax[:, :, i, j, 0]
            dj = argmax[:, :, i, j, 1]
            for ni in range(n):
                for ci in range(c):
                    dX[ni, ci, i * stride + di[ni, ci], j * stride + dj[ni, ci]] += dout[ni, ci, i, j]
    return dX


def init_cnn(seed=1):
    rng = np.random.default_rng(seed)
    return {
        "Wconv": rng.normal(0.0, np.sqrt(2.0 / 9), size=(6, 1, 3, 3)),
        "bconv": np.zeros(6),
        "Wfc": he_init(rng, 6 * 4 * 4, 2),
        "bfc": np.zeros(2),
    }


def cnn_forward(X, params):
    conv, conv_cache = conv_forward(X, params["Wconv"], params["bconv"], stride=1, pad=1)
    act = relu(conv)
    pooled, pool_cache = maxpool_forward(act, 2, 2)
    flat = pooled.reshape(len(X), -1)
    logits = flat @ params["Wfc"] + params["bfc"]
    cache = (conv, conv_cache, act, pool_cache, pooled, flat)
    return logits, cache


def cnn_loss_grads(X, y, params):
    logits, cache = cnn_forward(X, params)
    conv, conv_cache, act, pool_cache, pooled, flat = cache
    n = len(y)
    p = softmax(logits)
    loss = cross_entropy(logits, y)
    dlogits = (p - one_hot(y, 2)) / n
    grads = {
        "Wfc": flat.T @ dlogits,
        "bfc": dlogits.sum(axis=0),
    }
    dflat = dlogits @ params["Wfc"].T
    dpooled = dflat.reshape(pooled.shape)
    dact = maxpool_backward(dpooled, pool_cache)
    dconv = dact * (conv > 0)
    _, dW, db = conv_backward(dconv, conv_cache)
    grads["Wconv"] = dW
    grads["bconv"] = db
    return loss, grads, logits


def train_cnn(X, y, epochs=80, lr=0.3):
    params = init_cnn()
    history = []
    for _ in range(epochs):
        loss, grads, _ = cnn_loss_grads(X, y, params)
        history.append(loss)
        for k in params:
            params[k] -= lr * grads[k]
    return params, history


def train_linear(X, y, epochs=150, lr=0.25):
    flat = X.reshape(len(X), -1)
    rng = np.random.default_rng(0)
    W = he_init(rng, flat.shape[1], 2)
    b = np.zeros(2)
    n = len(y)
    for _ in range(epochs):
        logits = flat @ W + b
        dlogits = (softmax(logits) - one_hot(y, 2)) / n
        W -= lr * (flat.T @ dlogits)
        b -= lr * dlogits.sum(axis=0)
    return W, b


def main():
    X, y = make_images()
    Xtr, Xte, ytr, yte = train_test_split(X, y, seed=0)
    W, b = train_linear(Xtr, ytr)
    linear_pred = (Xte.reshape(len(Xte), -1) @ W + b).argmax(axis=1)
    params, history = train_cnn(Xtr, ytr)
    cnn_pred = cnn_forward(Xte, params)[0].argmax(axis=1)
    conv_out, _ = conv_forward(Xtr[:2], params["Wconv"], params["bconv"], stride=1, pad=1)
    print(f"卷积输出形状 {conv_out.shape}  （期望 batch=2, 通道=6, 高宽=8）")
    print(f"线性基线测试准确率 {accuracy(yte, linear_pred):.3f}")
    print(f"CNN 初始损失 {history[0]:.4f}  最终损失 {history[-1]:.4f}")
    print(f"CNN 测试准确率 {accuracy(yte, cnn_pred):.3f}")


if __name__ == "__main__":
    main()
