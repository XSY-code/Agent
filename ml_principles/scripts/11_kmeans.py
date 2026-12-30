"""第 11 课：K-Means。观察惯性是否逐轮下降。"""

from __future__ import annotations

import numpy as np


def make_data(seed=0):
    rng = np.random.default_rng(seed)
    centers = np.array([[0.0, 0.0], [4.0, 4.2], [0.2, 4.5]])
    chunks = [rng.normal(loc=c, scale=0.45, size=(60, 2)) for c in centers]
    return np.vstack(chunks)


def inertia(X, labels, centers):
    return float(np.sum((X - centers[labels]) ** 2))


def kmeans(X, k=3, epochs=40, seed=1):
    rng = np.random.default_rng(seed)
    centers = X[rng.choice(len(X), size=k, replace=False)].copy()
    history = []
    labels = np.zeros(len(X), dtype=int)
    for _ in range(epochs):
        dist = ((X[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
        labels = dist.argmin(axis=1)
        history.append(inertia(X, labels, centers))
        new_centers = centers.copy()
        for j in range(k):
            members = X[labels == j]
            if len(members) > 0:
                new_centers[j] = members.mean(axis=0)
        if np.allclose(new_centers, centers):
            centers = new_centers
            break
        centers = new_centers
    return labels, centers, history


def main():
    X = make_data()
    labels, centers, history = kmeans(X)
    print("第 11 课 K-Means")
    print("迭代惯性:", [round(v, 2) for v in history])
    print("惯性是否非增:", all(history[i] >= history[i + 1] - 1e-8 for i in range(len(history) - 1)))
    print("簇中心:")
    print(np.round(centers, 3))
    print("各簇样本数:", np.bincount(labels))


if __name__ == "__main__":
    main()
