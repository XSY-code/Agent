"""第 7 课：kNN 与高斯朴素贝叶斯。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import accuracy, standardize_apply, standardize_fit, train_test_split


def make_data(n=240, seed=0):
    rng = np.random.default_rng(seed)
    n0 = n // 2
    X0 = rng.normal(loc=[-1.0, -0.6], scale=[0.7, 0.8], size=(n0, 2))
    X1 = rng.normal(loc=[1.1, 0.9], scale=[0.8, 0.7], size=(n - n0, 2))
    X = np.vstack([X0, X1])
    y = np.array([0] * n0 + [1] * (n - n0))
    idx = rng.permutation(n)
    return X[idx], y[idx]


def knn_predict(X_train, y_train, X_query, k=5):
    preds = []
    for x in X_query:
        dist = np.linalg.norm(X_train - x, axis=1)
        idx = np.argpartition(dist, kth=k - 1)[:k]
        vals, counts = np.unique(y_train[idx], return_counts=True)
        preds.append(vals[np.argmax(counts)])
    return np.array(preds)


class GaussianNB:
    def fit(self, X, y):
        self.classes_ = np.unique(y)
        self.mean_ = {}
        self.var_ = {}
        self.prior_ = {}
        for c in self.classes_:
            Xc = X[y == c]
            self.mean_[c] = Xc.mean(axis=0)
            self.var_[c] = Xc.var(axis=0) + 1e-6
            self.prior_[c] = len(Xc) / len(X)
        return self

    def _log_gaussian(self, X, mean, var):
        return -0.5 * np.sum(np.log(2 * np.pi * var) + (X - mean) ** 2 / var, axis=1)

    def predict(self, X):
        scores = []
        for c in self.classes_:
            log_prob = np.log(self.prior_[c]) + self._log_gaussian(X, self.mean_[c], self.var_[c])
            scores.append(log_prob)
        scores = np.vstack(scores).T
        return self.classes_[np.argmax(scores, axis=1)]


def main():
    X, y = make_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, seed=4)
    mean, std = standardize_fit(X_train)
    X_train_s = standardize_apply(X_train, mean, std)
    X_test_s = standardize_apply(X_test, mean, std)

    print("第 7 课 kNN 与朴素贝叶斯")
    for k in (1, 3, 7):
        pred = knn_predict(X_train_s, y_train, X_test_s, k=k)
        print(f"kNN k={k} 测试准确率: {accuracy(y_test, pred):.3f}")

    nb = GaussianNB().fit(X_train_s, y_train)
    print("高斯朴素贝叶斯 测试准确率:", round(accuracy(y_test, nb.predict(X_test_s)), 3))


if __name__ == "__main__":
    main()
