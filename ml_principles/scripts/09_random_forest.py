"""第 9 课：随机森林。自助采样 + 每个节点随机看一部分特征。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import accuracy, train_test_split


def make_data(n=320, seed=1):
    rng = np.random.default_rng(seed)
    useful = rng.uniform(0, 10, size=(n, 2))
    noise = rng.normal(size=(n, 4))
    X = np.c_[useful, noise]
    y = (
        ((useful[:, 0] > 5) & (useful[:, 1] > 4))
        | ((useful[:, 0] < 4) & (useful[:, 1] < 3))
    ).astype(int)
    flip = rng.random(n) < 0.08
    y = np.where(flip, 1 - y, y)
    return X, y


def gini(y):
    if len(y) == 0:
        return 0.0
    p = np.bincount(y, minlength=2) / len(y)
    return 1.0 - np.sum(p ** 2)


class Node:
    def __init__(self, feature=None, threshold=None, left=None, right=None, prediction=None):
        self.feature = feature
        self.threshold = threshold
        self.left = left
        self.right = right
        self.prediction = prediction

    @property
    def is_leaf(self):
        return self.prediction is not None


class RandomTree:
    def __init__(self, max_depth=6, min_samples_split=4, max_features=3, rng=None):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.max_features = max_features
        self.rng = rng or np.random.default_rng(0)
        self.root = None

    def fit(self, X, y):
        self.root = self._build(X, y, 0)
        return self

    def _majority(self, y):
        return int(np.bincount(y, minlength=2).argmax())

    def _best_split(self, X, y):
        n, d = X.shape
        feat_idx = self.rng.choice(d, size=min(self.max_features, d), replace=False)
        parent = gini(y)
        best_gain, best_feature, best_threshold = 0.0, None, None
        for feature in feat_idx:
            values = np.unique(X[:, feature])
            if len(values) == 1:
                continue
            for threshold in (values[:-1] + values[1:]) / 2.0:
                left = X[:, feature] <= threshold
                n_left = int(left.sum())
                if n_left == 0 or n_left == n:
                    continue
                gain = parent - (
                    (n_left / n) * gini(y[left]) + (1 - n_left / n) * gini(y[~left])
                )
                if gain > best_gain:
                    best_gain, best_feature, best_threshold = gain, int(feature), float(threshold)
        return best_feature, best_threshold, best_gain

    def _build(self, X, y, depth):
        if depth >= self.max_depth or len(y) < self.min_samples_split or gini(y) == 0:
            return Node(prediction=self._majority(y))
        feature, threshold, gain = self._best_split(X, y)
        if feature is None or gain <= 1e-12:
            return Node(prediction=self._majority(y))
        left = X[:, feature] <= threshold
        return Node(
            feature,
            threshold,
            self._build(X[left], y[left], depth + 1),
            self._build(X[~left], y[~left], depth + 1),
        )

    def predict(self, X):
        preds = []
        for x in X:
            node = self.root
            while not node.is_leaf:
                node = node.left if x[node.feature] <= node.threshold else node.right
            preds.append(node.prediction)
        return np.array(preds)


class RandomForest:
    def __init__(self, n_trees=51, max_depth=7, max_features=3, seed=0):
        self.n_trees = n_trees
        self.max_depth = max_depth
        self.max_features = max_features
        self.rng = np.random.default_rng(seed)
        self.trees = []

    def fit(self, X, y):
        n = len(X)
        self.trees = []
        for i in range(self.n_trees):
            sample_idx = self.rng.integers(0, n, size=n)
            tree = RandomTree(
                max_depth=self.max_depth,
                max_features=self.max_features,
                rng=np.random.default_rng(int(self.rng.integers(0, 1_000_000_000))),
            )
            tree.fit(X[sample_idx], y[sample_idx])
            self.trees.append(tree)
        return self

    def predict(self, X):
        votes = np.vstack([tree.predict(X) for tree in self.trees])
        preds = []
        for col in votes.T:
            vals, counts = np.unique(col, return_counts=True)
            preds.append(vals[np.argmax(counts)])
        return np.array(preds)


def main():
    from importlib.machinery import SourceFileLoader

    tree_mod = SourceFileLoader(
        "decision_tree_lesson",
        str(Path(__file__).resolve().parent / "08_decision_tree.py"),
    ).load_module()

    X, y = make_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, seed=6)
    single = tree_mod.DecisionTree(max_depth=10).fit(X_train, y_train)
    forest = RandomForest().fit(X_train, y_train)

    print("第 9 课 随机森林")
    print("单棵树 训练/测试准确率:", round(accuracy(y_train, single.predict(X_train)), 3), round(accuracy(y_test, single.predict(X_test)), 3))
    print("随机森林 训练/测试准确率:", round(accuracy(y_train, forest.predict(X_train)), 3), round(accuracy(y_test, forest.predict(X_test)), 3))


if __name__ == "__main__":
    main()
