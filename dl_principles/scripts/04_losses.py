"""第 4 课：MSE、稳定 softmax 与交叉熵。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import cross_entropy, mse, softmax


def unstable_softmax(z):
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def main():
    y_true = np.array([3.0, -0.5, 2.0, 7.0])
    y_pred = np.array([2.5, 0.0, 2.0, 8.0])
    print("回归 MSE")
    print(f"  MSE = {mse(y_true, y_pred):.4f}")

    logits = np.array([[2.0, 1.0, 0.1], [0.2, 0.2, 0.2]])
    print("稳定 softmax")
    print(np.round(softmax(logits), 4))

    big = np.array([[1000.0, 1001.0, 999.0]])
    print("大 logits 时不稳定 softmax 可能溢出")
    with np.errstate(over="ignore", invalid="ignore"):
        print("  不稳定:", unstable_softmax(big))
    print("  稳定  :", np.round(softmax(big), 4))

    y = np.array([0, 1])
    print("交叉熵")
    print(f"  当前 logits 的平均交叉熵 = {cross_entropy(logits, y):.4f}")
    good = np.array([[4.0, 0.2, 0.1], [0.1, 3.5, 0.0]])
    bad = np.array([[0.1, 3.0, 0.2], [2.5, 0.1, 0.0]])
    print(f"  预测较准时交叉熵 = {cross_entropy(good, y):.4f}")
    print(f"  预测较错时交叉熵 = {cross_entropy(bad, y):.4f}")


if __name__ == "__main__":
    main()
