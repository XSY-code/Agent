"""第 12 课：自编码器与二维 VAE。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import he_init, mse, relu


def make_two_blobs(n=300, seed=0):
    rng = np.random.default_rng(seed)
    n1 = n // 2
    a = rng.normal(loc=[-1.5, -1.5], scale=0.35, size=(n1, 2))
    b = rng.normal(loc=[1.5, 1.5], scale=0.35, size=(n - n1, 2))
    X = np.vstack([a, b])
    rng.shuffle(X)
    return X


def train_ae(X, hidden=8, latent=1, epochs=600, lr=0.005, seed=1):
    rng = np.random.default_rng(seed)
    We1 = he_init(rng, 2, hidden)
    be1 = np.zeros(hidden)
    We2 = he_init(rng, hidden, latent)
    be2 = np.zeros(latent)
    Wd1 = he_init(rng, latent, hidden)
    bd1 = np.zeros(hidden)
    Wd2 = he_init(rng, hidden, 2)
    bd2 = np.zeros(2)
    n = len(X)
    for _ in range(epochs):
        h1 = relu(X @ We1 + be1)
        z = h1 @ We2 + be2
        h2 = relu(z @ Wd1 + bd1)
        Xhat = h2 @ Wd2 + bd2
        dXhat = 2.0 * (Xhat - X) / n
        dWd2 = h2.T @ dXhat
        dbd2 = dXhat.sum(axis=0)
        dh2 = dXhat @ Wd2.T
        dz_pre = dh2 * (h2 > 0)
        dWd1 = z.T @ dz_pre
        dbd1 = dz_pre.sum(axis=0)
        dz = dz_pre @ Wd1.T
        dWe2 = h1.T @ dz
        dbe2 = dz.sum(axis=0)
        dh1 = dz @ We2.T
        dh1_pre = dh1 * (h1 > 0)
        We1 -= lr * (X.T @ dh1_pre)
        be1 -= lr * dh1_pre.sum(axis=0)
        We2 -= lr * dWe2
        be2 -= lr * dbe2
        Wd1 -= lr * dWd1
        bd1 -= lr * dbd1
        Wd2 -= lr * dWd2
        bd2 -= lr * dbd2
    h1 = relu(X @ We1 + be1)
    z = h1 @ We2 + be2
    Xhat = relu(z @ Wd1 + bd1) @ Wd2 + bd2
    return mse(X, Xhat)


def train_vae(X, hidden=16, latent=2, epochs=500, lr=0.02, seed=2):
    rng = np.random.default_rng(seed)
    We = he_init(rng, 2, hidden)
    be = np.zeros(hidden)
    Wmu = he_init(rng, hidden, latent)
    bmu = np.zeros(latent)
    Wlv = he_init(rng, hidden, latent)
    blv = np.zeros(latent)
    Wd = he_init(rng, latent, hidden)
    bd = np.zeros(hidden)
    Wo = he_init(rng, hidden, 2)
    bo = np.zeros(2)
    n = len(X)
    for _ in range(epochs):
        h = np.tanh(X @ We + be)
        mu = h @ Wmu + bmu
        logvar = np.clip(h @ Wlv + blv, -6.0, 2.0)
        std = np.exp(0.5 * logvar)
        eps = rng.normal(size=mu.shape)
        z = mu + std * eps
        hd = np.tanh(z @ Wd + bd)
        Xhat = hd @ Wo + bo
        recon = np.mean((Xhat - X) ** 2)
        kl = -0.5 * np.mean(np.sum(1 + logvar - mu ** 2 - np.exp(logvar), axis=1))
        # 反向
        dXhat = 2.0 * (Xhat - X) / n
        dWo = hd.T @ dXhat
        dbo = dXhat.sum(axis=0)
        dhd = dXhat @ Wo.T
        dhd_pre = dhd * (1 - hd ** 2)
        dWd = z.T @ dhd_pre
        dbd = dhd_pre.sum(axis=0)
        dz = dhd_pre @ Wd.T
        dmu = dz + mu / n
        dlogvar = dz * eps * 0.5 * std + 0.5 * (np.exp(logvar) - 1.0) / n
        dh_mu = dmu @ Wmu.T
        dh_lv = dlogvar @ Wlv.T
        dh = (dh_mu + dh_lv) * (1 - h ** 2)
        We -= lr * (X.T @ dh)
        be -= lr * dh.sum(axis=0)
        Wmu -= lr * (h.T @ dmu)
        bmu -= lr * dmu.sum(axis=0)
        Wlv -= lr * (h.T @ dlogvar)
        blv -= lr * dlogvar.sum(axis=0)
        Wd -= lr * dWd
        bd -= lr * dbd
        Wo -= lr * dWo
        bo -= lr * dbo
    h = np.tanh(X @ We + be)
    mu = h @ Wmu + bmu
    logvar = np.clip(h @ Wlv + blv, -6.0, 2.0)
    z = mu
    Xhat = np.tanh(z @ Wd + bd) @ Wo + bo
    z_sample = rng.normal(size=(200, latent))
    gen = np.tanh(z_sample @ Wd + bd) @ Wo + bo
    return mse(X, Xhat), float(kl), gen.mean(axis=0), gen.std(axis=0)


def main():
    X = make_two_blobs()
    ae_mse = train_ae(X)
    vae_mse, kl, gen_mean, gen_std = train_vae(X)
    print(f"自编码器重建 MSE {ae_mse:.4f}")
    print(f"VAE 重建 MSE {vae_mse:.4f}  KL {kl:.4f}")
    print(f"VAE 采样均值 {np.round(gen_mean, 3)}  标准差 {np.round(gen_std, 3)}")
    print(f"真实数据均值 {np.round(X.mean(axis=0), 3)}  标准差 {np.round(X.std(axis=0), 3)}")


if __name__ == "__main__":
    main()
