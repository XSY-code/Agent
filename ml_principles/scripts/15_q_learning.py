"""第 15 课：格子世界里的表格 Q-learning。"""

from __future__ import annotations

import numpy as np

# 0 空地, 1 陷阱, 2 终点
GRID = np.array([
    [0, 0, 0, 0],
    [0, 1, 0, 1],
    [0, 0, 0, 0],
    [1, 0, 0, 2],
])
ACTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # 上下左右
ACTION_NAMES = ["上", "下", "左", "右"]
START = (0, 0)


def state_id(pos):
    return pos[0] * GRID.shape[1] + pos[1]


def step(pos, action):
    dr, dc = ACTIONS[action]
    nr = min(max(pos[0] + dr, 0), GRID.shape[0] - 1)
    nc = min(max(pos[1] + dc, 0), GRID.shape[1] - 1)
    nxt = (nr, nc)
    cell = GRID[nxt]
    if cell == 1:
        return nxt, -5.0, True
    if cell == 2:
        return nxt, 8.0, True
    return nxt, -0.1, False


def choose_action(q, s, epsilon, rng):
    if rng.random() < epsilon:
        return int(rng.integers(0, len(ACTIONS)))
    return int(np.argmax(q[s]))


def train(episodes=400, alpha=0.2, gamma=0.95, epsilon=0.2, seed=0):
    rng = np.random.default_rng(seed)
    q = np.zeros((GRID.size, len(ACTIONS)))
    returns = []
    for _ in range(episodes):
        pos = START
        total = 0.0
        for _ in range(40):
            s = state_id(pos)
            a = choose_action(q, s, epsilon, rng)
            nxt, reward, done = step(pos, a)
            s_next = state_id(nxt)
            target = reward if done else reward + gamma * np.max(q[s_next])
            q[s, a] += alpha * (target - q[s, a])
            pos = nxt
            total += reward
            if done:
                break
        returns.append(total)
    return q, returns


def greedy_rollout(q, max_steps=20):
    pos = START
    path = [pos]
    total = 0.0
    for _ in range(max_steps):
        a = int(np.argmax(q[state_id(pos)]))
        pos, reward, done = step(pos, a)
        path.append(pos)
        total += reward
        if done:
            break
    return path, total


def main():
    q, returns = train()
    path, total = greedy_rollout(q)
    print("第 15 课 Q-learning")
    print("前 20 局平均回报:", round(float(np.mean(returns[:20])), 3))
    print("后 20 局平均回报:", round(float(np.mean(returns[-20:])), 3))
    print("贪婪策略路径:", path)
    print("贪婪策略回报:", round(total, 3))
    print("起点最优动作:", ACTION_NAMES[int(np.argmax(q[state_id(START)]))])


if __name__ == "__main__":
    main()
