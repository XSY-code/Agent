"""第 8 课：CART 分类树，切分准则为基尼不纯度。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import accuracy, train_test_split


def make_data(n=260, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.uniform(0, 10, size=(n, 2))
    # 非线性边界：右上或左下更可能为正类
    y = (((X[:, 0] > 5) & (X[:, 1] > 4)) | ((X[:, 0] < 4) & (X[:, 1] < 3))).astype(int)
    flip = rng.random(n) < 0.05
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


class DecisionTree:
    def __init__(self, max_depth=4, min_samples_split=4):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.root = None

    def fit(self, X, y):
        self.root = self._build(X, y, depth=0)
        return self

    def _majority(self, y):
        return int(np.bincount(y, minlength=2).argmax())

    def _best_split(self, X, y):
        n, d = X.shape
        parent = gini(y)
        best_gain = 0.0
        best_feature, best_threshold = None, None
        for feature in range(d):
            values = np.unique(X[:, feature])
            if len(values) == 1:
                continue
            thresholds = (values[:-1] + values[1:]) / 2.0
            for threshold in thresholds:
                left = X[:, feature] <= threshold
                if left.sum() == 0 or left.sum() == n:
                    continue
                gain = parent - (left.mean() * gini(y[left]) + (1 - left.mean()) * gini(y[~left]))
                if gain > best_gain:
                    best_gain = gain
                    best_feature = feature
                    best_threshold = threshold
        return best_feature, best_threshold, best_gain

    def _build(self, X, y, depth):
        if (
            depth >= self.max_depth
            or len(y) < self.min_samples_split
            or gini(y) == 0.0
        ):
            return Node(prediction=self._majority(y))
        feature, threshold, gain = self._best_split(X, y)
        if feature is None or gain <= 1e-12:
            return Node(prediction=self._majority(y))
        left_mask = X[:, feature] <= threshold
        left = self._build(X[left_mask], y[left_mask], depth + 1)
        right = self._build(X[~left_mask], y[~left_mask], depth + 1)
        return Node(feature, threshold, left, right)

    def _predict_one(self, x, node):
        while not node.is_leaf:
            node = node.left if x[node.feature] <= node.threshold else node.right
        return node.prediction

    def predict(self, X):
        return np.array([self._predict_one(x, self.root) for x in X])


def main():
    X, y = make_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, seed=5)
    print("第 8 课 决策树")
    for depth in (2, 4, 8):
        tree = DecisionTree(max_depth=depth).fit(X_train, y_train)
        print(
            f"max_depth={depth}  训练准确率={accuracy(y_train, tree.predict(X_train)):.3f}  "
            f"测试准确率={accuracy(y_test, tree.predict(X_test)):.3f}"
        )


if __name__ == "__main__":
    main()
