"""第 13 课：高斯混合模型的 EM 训练。"""

from __future__ import annotations

import numpy as np


def make_data(seed=0):
    rng = np.random.default_rng(seed)
    X0 = rng.normal(loc=[-2.0, -1.0], scale=[0.5, 0.6], size=(80, 2))
    X1 = rng.normal(loc=[2.2, 1.8], scale=[0.7, 0.4], size=(90, 2))
    return np.vstack([X0, X1])


def log_gaussian(X, mu, cov):
    d = X.shape[1]
    cov = cov + 1e-6 * np.eye(d)
    sign, logdet = np.linalg.slogdet(cov)
    inv = np.linalg.inv(cov)
    diff = X - mu
    quad = np.sum(diff @ inv * diff, axis=1)
    return -0.5 * (d * np.log(2 * np.pi) + logdet + quad)


def logsumexp(a, axis=1, keepdims=True):
    m = np.max(a, axis=axis, keepdims=True)
    return m + np.log(np.sum(np.exp(a - m), axis=axis, keepdims=keepdims))


def gmm_em(X, k=2, epochs=40, seed=1):
    rng = np.random.default_rng(seed)
    n, d = X.shape
    mu = X[rng.choice(n, size=k, replace=False)].copy()
    cov = np.array([np.cov(X.T) + 1e-3 * np.eye(d) for _ in range(k)])
    pi = np.full(k, 1.0 / k)
    history = []

    for _ in range(epochs):
        log_prob = np.column_stack([
            np.log(pi[j] + 1e-12) + log_gaussian(X, mu[j], cov[j])
            for j in range(k)
        ])
        log_norm = logsumexp(log_prob, axis=1, keepdims=True)
        history.append(float(np.sum(log_norm)))
        resp = np.exp(log_prob - log_norm)

        Nk = resp.sum(axis=0) + 1e-12
        pi = Nk / n
        mu = (resp.T @ X) / Nk[:, None]
        for j in range(k):
            diff = X - mu[j]
            cov[j] = (resp[:, j][:, None] * diff).T @ diff / Nk[j]
    return pi, mu, cov, resp, history


def main():
    X = make_data()
    pi, mu, cov, resp, history = gmm_em(X)
    print("第 13 课 GMM + EM")
    print("对数似然前 5 轮:", [round(v, 2) for v in history[:5]])
    print("对数似然后 5 轮:", [round(v, 2) for v in history[-5:]])
    diffs = np.diff(history)
    print("似然下降次数:", int(np.sum(diffs < -1e-6)))
    print("混合权重:", np.round(pi, 3))
    print("估计均值:")
    print(np.round(mu, 3))
    print("平均最大责任度:", round(float(resp.max(axis=1).mean()), 3))


if __name__ == "__main__":
    main()
