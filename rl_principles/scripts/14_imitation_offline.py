"""第 14 课：行为克隆，以及离线数据上直接做 Q-learning 的风险。"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent))
from common import GridWorld, MLP, one_hot, softmax


def expert_action(env, s):
    """一条手写专家：先向上离开底边，再向右走向终点附近。"""
    r, c = env.id_to_pos(s)
    if r > 0 and (r, c) != env.goal:
        # 避开陷阱列：在第 3 列先不要盲目向右
        if c == 3 and r == 2:
            return 0  # 上
        if c == 3 and r == 0:
            return 3
        return 0 if r > 0 else 3
    if c < 3:
        return 3
    return 0


def collect_expert(n_episodes=80, seed=0):
    env = GridWorld(slip=0.0, seed=seed)
    data = []
    for _ in range(n_episodes):
        s = env.reset()
        for _ in range(20):
            a = expert_action(env, s)
            ns, r, done = env.step(a)
            data.append((s, a, r, ns, done))
            s = ns
            if done:
                break
    return data


def collect_random(n_episodes=80, seed=1):
    env = GridWorld(slip=0.0, seed=seed)
    rng = np.random.default_rng(seed)
    data = []
    for _ in range(n_episodes):
        s = env.reset()
        for _ in range(20):
            a = int(rng.integers(0, 4))
            ns, r, done = env.step(a)
            data.append((s, a, r, ns, done))
            s = ns
            if done:
                break
    return data


def behavior_cloning(data, n_states=16, n_actions=4, epochs=80, lr=0.2, seed=0):
    net = MLP([n_states, 32, n_actions], seed=seed)
    S = np.array([d[0] for d in data])
    A = np.array([d[1] for d in data])
    X = one_hot(S, n_states)
    for _ in range(epochs):
        p = softmax(net.forward(X))
        dout = p.copy()
        dout[np.arange(len(A)), A] -= 1.0
        dout /= len(A)
        gW, gb = net.backward(dout)
        net.apply_grads(gW, gb, lr)
    return net


def offline_q(data, n_states=16, n_actions=4, epochs=60, gamma=0.95, lr=0.1, seed=0):
    """在固定数据集上反复做 Q-learning 更新。数据覆盖不足时，没见过的动作会被乐观估计。"""
    Q = np.zeros((n_states, n_actions))
    rng = np.random.default_rng(seed)
    for _ in range(epochs):
        for i in rng.permutation(len(data)):
            s, a, r, ns, done = data[i]
            target = r if done else r + gamma * np.max(Q[ns])
            Q[s, a] += lr * (target - Q[s, a])
    return Q


def eval_policy_from_net(net, n=40, seed=2):
    env = GridWorld(slip=0.0, seed=seed)
    totals = []
    for _ in range(n):
        s = env.reset()
        total = 0.0
        for _ in range(25):
            a = int(np.argmax(softmax(net.forward(one_hot([s], env.n_states)))[0]))
            s, r, done = env.step(a)
            total += r
            if done:
                break
        totals.append(total)
    return float(np.mean(totals))


def unseen_greedy_rate(data, Q):
    seen = {(s, a) for s, a, *_ in data}
    env = GridWorld()
    unseen = 0
    total = 0
    for s in range(env.n_states):
        pos = env.id_to_pos(s)
        if env.is_terminal_pos(pos) or pos == env.wall:
            continue
        a = int(np.argmax(Q[s]))
        total += 1
        if (s, a) not in seen:
            unseen += 1
    return unseen / max(total, 1)


def eval_q(Q, n=40, seed=2):
    env = GridWorld(slip=0.0, seed=seed)
    totals = []
    for _ in range(n):
        s = env.reset()
        total = 0.0
        for _ in range(25):
            s, r, done = env.step(int(np.argmax(Q[s])))
            total += r
            if done:
                break
        totals.append(total)
    return float(np.mean(totals))


def main():
    expert = collect_expert()
    mixed = collect_expert(40, seed=0) + collect_random(80, seed=1)
    bc = behavior_cloning(expert)
    Q_expert = offline_q(expert)
    Q_mixed = offline_q(mixed)
    print("第 14 课 模仿学习与离线 Q")
    print("专家数据条数:", len(expert), "混合数据条数:", len(mixed))
    print("行为克隆评估回报:", round(eval_policy_from_net(bc), 3))
    print("只用专家数据做离线 Q 的评估回报:", round(eval_q(Q_expert), 3))
    print("专家+随机数据做离线 Q 的评估回报:", round(eval_q(Q_mixed), 3))
    print("专家数据上，贪婪动作从未在数据中出现的状态比例:", round(unseen_greedy_rate(expert, Q_expert), 3))
    print("混合数据上，贪婪动作从未在数据中出现的状态比例:", round(unseen_greedy_rate(mixed, Q_mixed), 3))
    print("没出现过的 (s,a) 其 Q 往往停在初始值。若初始值偏高，贪婪策略会偏向这些没被数据纠正过的动作。")


if __name__ == "__main__":
    main()
