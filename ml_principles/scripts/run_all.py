"""依次运行本教程全部脚本。"""

from __future__ import annotations

import runpy
from pathlib import Path

SCRIPTS = [
    "04_linear_regression.py",
    "05_logistic_regression.py",
    "06_ridge_lasso.py",
    "07_knn_naive_bayes.py",
    "08_decision_tree.py",
    "09_random_forest.py",
    "10_linear_svm.py",
    "11_kmeans.py",
    "12_pca.py",
    "13_gmm_em.py",
    "14_mlp.py",
    "15_q_learning.py",
]


def main():
    root = Path(__file__).resolve().parent
    for name in SCRIPTS:
        print("=" * 60)
        runpy.run_path(str(root / name), run_name="__main__")
        print()


if __name__ == "__main__":
    main()
