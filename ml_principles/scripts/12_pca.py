"""第 12 课：用 SVD 实现 PCA。"""

from __future__ import annotations

import numpy as np


def make_data(n=200, seed=0):
    rng = np.random.default_rng(seed)
    z = rng.normal(size=n)
    x1 = 2.0 * z + rng.normal(0, 0.25, size=n)
    x2 = 1.4 * z + rng.normal(0, 0.25, size=n)
    x3 = rng.normal(0, 0.3, size=n)
    return np.c_[x1, x2, x3]


def pca(X, k):
    mu = X.mean(axis=0)
    Xc = X - mu
    _, S, Vt = np.linalg.svd(Xc, full_matrices=False)
    components = Vt[:k]
    Z = Xc @ components.T
    explained = (S ** 2) / np.sum(S ** 2)
    X_hat = Z @ components + mu
    recon_mse = float(np.mean((X - X_hat) ** 2))
    return Z, components, mu, explained, recon_mse


def main():
    X = make_data()
    print("第 12 课 PCA")
    for k in (1, 2, 3):
        Z, components, mu, explained, recon_mse = pca(X, k)
        print(
            f"k={k}  累计解释方差比={explained[:k].sum():.3f}  "
            f"重构MSE={recon_mse:.4f}  新坐标形状={Z.shape}"
        )
    _, components, _, explained, _ = pca(X, 1)
    print("各主成分解释方差比:", np.round(explained, 3))
    print("第一主成分方向:", np.round(components[0], 3))


if __name__ == "__main__":
    main()
