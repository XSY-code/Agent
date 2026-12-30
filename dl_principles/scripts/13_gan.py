"""第 13 课：一维 GAN，让生成分布靠近真实高斯。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import sigmoid


def sample_real(n, rng):
    return rng.normal(4.0, 0.5, size=(n, 1))


def sample_noise(n, rng):
    return rng.normal(0.0, 1.0, size=(n, 1))


def features(x):
    # 同时看样本值和平方，判别器才能察觉方差是否匹配
    return np.concatenate([x, x ** 2], axis=1)


def init_params(seed=0):
    rng = np.random.default_rng(seed)
    return {
        "Gw": np.array([[0.3]]),
        "Gb": np.array([0.0]),
        "Dw": rng.normal(0.0, 0.3, size=(2, 12)),
        "Db": np.zeros(12),
        "Dw2": rng.normal(0.0, 0.3, size=(12, 1)),
        "Db2": np.zeros(1),
    }


def generate(z, params):
    return z @ params["Gw"] + params["Gb"]


def discriminate(x, params):
    feat = features(x)
    h = np.tanh(feat @ params["Dw"] + params["Db"])
    prob = sigmoid(h @ params["Dw2"] + params["Db2"])
    return prob, h, feat


def train(steps=2500, batch=64, d_lr=0.04, g_lr=0.03, seed=0):
    rng = np.random.default_rng(seed)
    params = init_params(seed)
    for step in range(1, steps + 1):
        real = sample_real(batch, rng)
        fake = generate(sample_noise(batch, rng), params)
        d_real, hr, fr = discriminate(real, params)
        d_fake, hf, ff = discriminate(fake, params)

        dlogit_real = (d_real - 1.0) / batch
        dlogit_fake = d_fake / batch
        params["Dw2"] -= d_lr * (hr.T @ dlogit_real + hf.T @ dlogit_fake)
        params["Db2"] -= d_lr * (dlogit_real.sum(axis=0) + dlogit_fake.sum(axis=0))
        dhr = (dlogit_real @ params["Dw2"].T) * (1 - hr ** 2)
        dhf = (dlogit_fake @ params["Dw2"].T) * (1 - hf ** 2)
        params["Dw"] -= d_lr * (fr.T @ dhr + ff.T @ dhf)
        params["Db"] -= d_lr * (dhr.sum(axis=0) + dhf.sum(axis=0))

        z = sample_noise(batch, rng)
        fake = generate(z, params)
        d_fake, hf, ff = discriminate(fake, params)
        dlogit = (d_fake - 1.0) / batch
        dfeat = (dlogit @ params["Dw2"].T) * (1 - hf ** 2) @ params["Dw"].T
        dfake = dfeat[:, :1] + 2.0 * fake * dfeat[:, 1:]
        params["Gw"] -= g_lr * (z.T @ dfake)
        params["Gb"] -= g_lr * dfake.sum(axis=0)

        if step in {1, 500, 1500, steps}:
            probe = generate(sample_noise(800, rng), params)
            print(
                f"step {step:4d}  生成均值 {probe.mean():.3f}  生成标准差 {probe.std():.3f}  "
                f"D(真) {d_real.mean():.3f}  D(假) {d_fake.mean():.3f}"
            )
    return params


def main():
    print("真实分布：均值 4.000  标准差 0.500")
    train()


if __name__ == "__main__":
    main()
