"""依次运行本教程全部脚本。"""

from __future__ import annotations

import runpy
from pathlib import Path

SCRIPTS = [
    "03_value_and_returns.py",
    "04_dynamic_programming.py",
    "05_monte_carlo.py",
    "06_td_sarsa_q.py",
    "07_bandits.py",
    "08_dqn.py",
    "09_reinforce.py",
    "10_actor_critic.py",
    "11_ppo.py",
    "12_ddpg.py",
    "13_dyna_q.py",
    "14_imitation_offline.py",
    "15_toy_rlhf_grpo.py",
]


def main():
    root = Path(__file__).resolve().parent
    for name in SCRIPTS:
        print("=" * 60)
        runpy.run_path(str(root / name), run_name="__main__")
        print()


if __name__ == "__main__":
    main()
