"""依次运行本教程全部脚本。"""

from __future__ import annotations

import runpy
from pathlib import Path

SCRIPTS = [
    "03_perceptron_mlp.py",
    "04_losses.py",
    "05_backprop.py",
    "06_optimizers.py",
    "07_regularization.py",
    "08_cnn.py",
    "09_rnn.py",
    "10_lstm_gru.py",
    "11_attention.py",
    "12_autoencoder_vae.py",
    "13_gan.py",
]


def main():
    root = Path(__file__).resolve().parent
    for name in SCRIPTS:
        print("=" * 60)
        print(name)
        runpy.run_path(str(root / name), run_name="__main__")
        print()


if __name__ == "__main__":
    main()
