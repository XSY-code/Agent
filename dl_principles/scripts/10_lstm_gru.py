"""第 10 课：LSTM / GRU 与普通 RNN 在长依赖任务上对照。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import accuracy, cross_entropy, one_hot, sigmoid, softmax


def make_memory_task(n=180, length=25, seed=1):
    rng = np.random.default_rng(seed)
    X = rng.normal(0.0, 2.0, size=(n, length, 1))
    first = rng.choice([-1.0, 1.0], size=n)
    X[:, 0, 0] = first
    y = (first > 0).astype(int)
    return X, y


def clip_grads(grads, max_norm=5.0):
    total = np.sqrt(sum(np.sum(g ** 2) for g in grads.values()))
    if total > max_norm:
        scale = max_norm / (total + 1e-8)
        for k in grads:
            grads[k] *= scale


def init_rnn(hidden=12, seed=1):
    rng = np.random.default_rng(seed)
    return {
        "Wxh": rng.normal(0, 0.2, size=(1, hidden)),
        "Whh": rng.normal(0, 0.2, size=(hidden, hidden)),
        "bh": np.zeros(hidden),
        "Why": rng.normal(0, 0.2, size=(hidden, 2)),
        "by": np.zeros(2),
    }


def rnn_forward(X, params):
    n, t, _ = X.shape
    h = np.zeros((n, params["bh"].shape[0]))
    hs = []
    for i in range(t):
        h = np.tanh(X[:, i] @ params["Wxh"] + h @ params["Whh"] + params["bh"])
        hs.append(h)
    return hs[-1] @ params["Why"] + params["by"], hs


def rnn_grads(X, y, params):
    logits, hs = rnn_forward(X, params)
    n, t, _ = X.shape
    dlogits = (softmax(logits) - one_hot(y, 2)) / n
    grads = {k: np.zeros_like(v) for k, v in params.items()}
    grads["Why"] = hs[-1].T @ dlogits
    grads["by"] = dlogits.sum(axis=0)
    dh = dlogits @ params["Why"].T
    for i in range(t - 1, -1, -1):
        h = hs[i]
        h_prev = hs[i - 1] if i > 0 else np.zeros_like(h)
        da = dh * (1 - h ** 2)
        grads["Wxh"] += X[:, i].T @ da
        grads["Whh"] += h_prev.T @ da
        grads["bh"] += da.sum(axis=0)
        dh = da @ params["Whh"].T
    return cross_entropy(logits, y), grads, logits


def init_lstm(hidden=12, seed=2):
    rng = np.random.default_rng(seed)
    concat = 1 + hidden
    scale = 0.2
    params = {}
    for name in ["f", "i", "c", "o"]:
        params[f"W{name}"] = rng.normal(0, scale, size=(concat, hidden))
        params[f"b{name}"] = np.zeros(hidden)
    params["bf"] = np.ones(hidden)  # 初期更倾向记住
    params["Why"] = rng.normal(0, scale, size=(hidden, 2))
    params["by"] = np.zeros(2)
    return params


def lstm_forward(X, params):
    n, t, _ = X.shape
    hidden = params["bf"].shape[0]
    h = np.zeros((n, hidden))
    c = np.zeros((n, hidden))
    caches = []
    forget_means = []
    for i in range(t):
        concat = np.concatenate([h, X[:, i]], axis=1)
        f = sigmoid(concat @ params["Wf"] + params["bf"])
        inp = sigmoid(concat @ params["Wi"] + params["bi"])
        g = np.tanh(concat @ params["Wc"] + params["bc"])
        o = sigmoid(concat @ params["Wo"] + params["bo"])
        c_prev = c
        c = f * c_prev + inp * g
        h = o * np.tanh(c)
        caches.append((concat, f, inp, g, o, c_prev, c, h))
        forget_means.append(float(f.mean()))
    logits = h @ params["Why"] + params["by"]
    return logits, caches, forget_means


def lstm_grads(X, y, params):
    logits, caches, forget_means = lstm_forward(X, params)
    n = len(y)
    dlogits = (softmax(logits) - one_hot(y, 2)) / n
    grads = {k: np.zeros_like(v) for k, v in params.items()}
    h_last = caches[-1][-1]
    grads["Why"] = h_last.T @ dlogits
    grads["by"] = dlogits.sum(axis=0)
    dh = dlogits @ params["Why"].T
    dc = np.zeros_like(h_last)
    for concat, f, inp, g, o, c_prev, c, h in reversed(caches):
        do = dh * np.tanh(c)
        dc = dc + dh * o * (1 - np.tanh(c) ** 2)
        df = dc * c_prev
        di = dc * g
        dg = dc * inp
        dc_prev = dc * f
        daf = df * f * (1 - f)
        dai = di * inp * (1 - inp)
        dag = dg * (1 - g ** 2)
        dao = do * o * (1 - o)
        grads["Wf"] += concat.T @ daf
        grads["Wi"] += concat.T @ dai
        grads["Wc"] += concat.T @ dag
        grads["Wo"] += concat.T @ dao
        grads["bf"] += daf.sum(axis=0)
        grads["bi"] += dai.sum(axis=0)
        grads["bc"] += dag.sum(axis=0)
        grads["bo"] += dao.sum(axis=0)
        dconcat = daf @ params["Wf"].T + dai @ params["Wi"].T + dag @ params["Wc"].T + dao @ params["Wo"].T
        hidden = h.shape[1]
        dh = dconcat[:, :hidden]
        dc = dc_prev
    return cross_entropy(logits, y), grads, logits, forget_means


def init_gru(hidden=12, seed=3):
    rng = np.random.default_rng(seed)
    concat = 1 + hidden
    scale = 0.2
    params = {
        "Wz": rng.normal(0, scale, size=(concat, hidden)),
        "Wr": rng.normal(0, scale, size=(concat, hidden)),
        "Wh": rng.normal(0, scale, size=(concat, hidden)),
        "bz": np.zeros(hidden),
        "br": np.zeros(hidden),
        "bh": np.zeros(hidden),
        "Why": rng.normal(0, scale, size=(hidden, 2)),
        "by": np.zeros(2),
    }
    return params


def gru_forward(X, params):
    n, t, _ = X.shape
    hidden = params["bz"].shape[0]
    h = np.zeros((n, hidden))
    caches = []
    for i in range(t):
        concat = np.concatenate([h, X[:, i]], axis=1)
        z = sigmoid(concat @ params["Wz"] + params["bz"])
        r = sigmoid(concat @ params["Wr"] + params["br"])
        concat_h = np.concatenate([r * h, X[:, i]], axis=1)
        h_hat = np.tanh(concat_h @ params["Wh"] + params["bh"])
        h_prev = h
        h = (1 - z) * h_prev + z * h_hat
        caches.append((concat, concat_h, z, r, h_hat, h_prev, h))
    logits = h @ params["Why"] + params["by"]
    return logits, caches


def gru_grads(X, y, params):
    logits, caches = gru_forward(X, params)
    n = len(y)
    dlogits = (softmax(logits) - one_hot(y, 2)) / n
    grads = {k: np.zeros_like(v) for k, v in params.items()}
    h_last = caches[-1][-1]
    grads["Why"] = h_last.T @ dlogits
    grads["by"] = dlogits.sum(axis=0)
    dh = dlogits @ params["Why"].T
    hidden = h_last.shape[1]
    for concat, concat_h, z, r, h_hat, h_prev, h in reversed(caches):
        dz = dh * (h_hat - h_prev)
        dh_hat = dh * z
        dh_prev = dh * (1 - z)
        daz = dz * z * (1 - z)
        dah = dh_hat * (1 - h_hat ** 2)
        grads["Wz"] += concat.T @ daz
        grads["bz"] += daz.sum(axis=0)
        grads["Wh"] += concat_h.T @ dah
        grads["bh"] += dah.sum(axis=0)
        dconcat_h = dah @ params["Wh"].T
        dr_h = dconcat_h[:, :hidden]
        dr = dr_h * h_prev
        dar = dr * r * (1 - r)
        grads["Wr"] += concat.T @ dar
        grads["br"] += dar.sum(axis=0)
        dconcat = daz @ params["Wz"].T + dar @ params["Wr"].T
        dh = dh_prev + dconcat[:, :hidden] + dr_h * r
    return cross_entropy(logits, y), grads, logits


class Adam:
    def __init__(self, params, lr=0.03):
        self.lr = lr
        self.m = {k: np.zeros_like(v) for k, v in params.items()}
        self.v = {k: np.zeros_like(v) for k, v in params.items()}
        self.t = 0

    def step(self, params, grads):
        self.t += 1
        for k in params:
            self.m[k] = 0.9 * self.m[k] + 0.1 * grads[k]
            self.v[k] = 0.999 * self.v[k] + 0.001 * (grads[k] ** 2)
            m_hat = self.m[k] / (1 - 0.9 ** self.t)
            v_hat = self.v[k] / (1 - 0.999 ** self.t)
            params[k] -= self.lr * m_hat / (np.sqrt(v_hat) + 1e-8)


def train(kind, X, y, epochs=250, lr=0.02):
    if kind == "rnn":
        params = init_rnn(hidden=16)
        step = rnn_grads
    elif kind == "lstm":
        params = init_lstm(hidden=16)
        step = lstm_grads
    else:
        params = init_gru(hidden=16)
        step = gru_grads
    opt = Adam(params, lr=lr)
    history = []
    extra = None
    for _ in range(epochs):
        out = step(X, y, params)
        loss, grads = out[0], out[1]
        extra = out[3] if kind == "lstm" else None
        history.append(loss)
        clip_grads(grads)
        opt.step(params, grads)
    return params, history, extra


def predict(kind, X, params):
    if kind == "rnn":
        return rnn_forward(X, params)[0].argmax(axis=1)
    if kind == "lstm":
        return lstm_forward(X, params)[0].argmax(axis=1)
    return gru_forward(X, params)[0].argmax(axis=1)


def main():
    X, y = make_memory_task()
    n_train = 140
    Xtr, ytr, Xte, yte = X[:n_train], y[:n_train], X[n_train:], y[n_train:]
    for kind in ["rnn", "lstm", "gru"]:
        params, history, extra = train(kind, Xtr, ytr)
        acc = accuracy(yte, predict(kind, Xte, params))
        msg = f"{kind:4s}  初始损失 {history[0]:.4f}  最终损失 {history[-1]:.4f}  测试准确率 {acc:.3f}"
        if extra is not None:
            msg += f"  最后一步遗忘门均值 {extra[-1]:.3f}"
        print(msg)


if __name__ == "__main__":
    main()
