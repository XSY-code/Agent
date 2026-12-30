"""强化学习教程共用环境与小工具。只用 NumPy。"""

from __future__ import annotations

import numpy as np


# ---------------------------------------------------------------------------
# 离散格子世界
# ---------------------------------------------------------------------------

class GridWorld:
    """4x4 格子。终点 +1，陷阱 -1，每步 -0.04。动作出界则停在原地。"""

    ACTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # 上、下、左、右
    ACTION_NAMES = ["上", "下", "左", "右"]

    def __init__(self, slip=0.0, seed=0):
        self.nrow, self.ncol = 4, 4
        self.n_states = 16
        self.n_actions = 4
        self.goal = (0, 3)
        self.trap = (1, 3)
        self.wall = (1, 1)
        self.start = (3, 0)
        self.slip = slip
        self.rng = np.random.default_rng(seed)
        self.pos = self.start

    def state_id(self, pos=None):
        r, c = self.pos if pos is None else pos
        return r * self.ncol + c

    def id_to_pos(self, sid):
        return divmod(sid, self.ncol)

    def is_terminal_pos(self, pos):
        return pos == self.goal or pos == self.trap

    def reset(self):
        self.pos = self.start
        return self.state_id()

    def _move(self, pos, action):
        dr, dc = self.ACTIONS[action]
        nr = min(max(pos[0] + dr, 0), self.nrow - 1)
        nc = min(max(pos[1] + dc, 0), self.ncol - 1)
        nxt = (nr, nc)
        if nxt == self.wall:
            return pos
        return nxt

    def step(self, action):
        if self.slip > 0 and self.rng.random() < self.slip:
            action = int(self.rng.integers(0, self.n_actions))
        nxt = self._move(self.pos, action)
        self.pos = nxt
        if nxt == self.goal:
            return self.state_id(), 1.0, True
        if nxt == self.trap:
            return self.state_id(), -1.0, True
        return self.state_id(), -0.04, False

    def transitions(self):
        """返回 P[s, a] = list of (prob, s_next, reward, done)，供动态规划使用。"""
        P = {}
        for sid in range(self.n_states):
            pos = self.id_to_pos(sid)
            P[sid] = {}
            for a in range(self.n_actions):
                if self.is_terminal_pos(pos) or pos == self.wall:
                    P[sid][a] = [(1.0, sid, 0.0, True)]
                    continue
                outcomes = {}
                candidates = [(1.0 - self.slip, a)]
                if self.slip > 0:
                    share = self.slip / self.n_actions
                    candidates = [(share, aa) for aa in range(self.n_actions)]
                    candidates[a] = (1.0 - self.slip + share, a)
                for prob, aa in candidates:
                    nxt = self._move(pos, aa)
                    ns = self.state_id(nxt)
                    if nxt == self.goal:
                        key = (ns, 1.0, True)
                    elif nxt == self.trap:
                        key = (ns, -1.0, True)
                    else:
                        key = (ns, -0.04, False)
                    outcomes[key] = outcomes.get(key, 0.0) + prob
                P[sid][a] = [(p, ns, r, d) for (ns, r, d), p in outcomes.items()]
        return P


class CliffWalking:
    """经典悬崖行走：4x12，掉崖 -100 并回到起点，每步 -1。"""

    ACTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    ACTION_NAMES = ["上", "下", "左", "右"]

    def __init__(self):
        self.nrow, self.ncol = 4, 12
        self.n_states = 48
        self.n_actions = 4
        self.start = (3, 0)
        self.goal = (3, 11)
        self.pos = self.start

    def state_id(self, pos=None):
        r, c = self.pos if pos is None else pos
        return r * self.ncol + c

    def reset(self):
        self.pos = self.start
        return self.state_id()

    def step(self, action):
        dr, dc = self.ACTIONS[action]
        nr = min(max(self.pos[0] + dr, 0), self.nrow - 1)
        nc = min(max(self.pos[1] + dc, 0), self.ncol - 1)
        nxt = (nr, nc)
        if nxt[0] == 3 and 1 <= nxt[1] <= 10:
            self.pos = self.start
            return self.state_id(), -100.0, False
        self.pos = nxt
        done = nxt == self.goal
        return self.state_id(), -1.0, done


# ---------------------------------------------------------------------------
# CartPole（与经典 Gym 动力学一致）
# ---------------------------------------------------------------------------

class CartPole:
    def __init__(self, seed=0):
        self.gravity = 9.8
        self.masscart = 1.0
        self.masspole = 0.1
        self.total_mass = 1.1
        self.length = 0.5
        self.polemass_length = 0.05
        self.force_mag = 10.0
        self.tau = 0.02
        self.theta_threshold = 12 * np.pi / 180
        self.x_threshold = 2.4
        self.max_steps = 200
        self.n_actions = 2
        self.obs_dim = 4
        self.rng = np.random.default_rng(seed)
        self.state = None
        self.steps = 0

    def reset(self):
        self.state = self.rng.uniform(-0.05, 0.05, size=4)
        self.steps = 0
        return self.state.copy()

    def step(self, action):
        x, x_dot, theta, theta_dot = self.state
        force = self.force_mag if int(action) == 1 else -self.force_mag
        costheta = np.cos(theta)
        sintheta = np.sin(theta)
        temp = (force + self.polemass_length * theta_dot ** 2 * sintheta) / self.total_mass
        thetaacc = (self.gravity * sintheta - costheta * temp) / (
            self.length * (4.0 / 3.0 - self.masspole * costheta ** 2 / self.total_mass)
        )
        xacc = temp - self.polemass_length * thetaacc * costheta / self.total_mass
        x = x + self.tau * x_dot
        x_dot = x_dot + self.tau * xacc
        theta = theta + self.tau * theta_dot
        theta_dot = theta_dot + self.tau * thetaacc
        self.state = np.array([x, x_dot, theta, theta_dot], dtype=float)
        self.steps += 1
        done = bool(
            abs(x) > self.x_threshold
            or abs(theta) > self.theta_threshold
            or self.steps >= self.max_steps
        )
        return self.state.copy(), 1.0, done


class PointMass:
    """一维连续控制：把质点停在原点。动作为加速度，范围 [-1, 1]。"""

    def __init__(self, seed=0):
        self.rng = np.random.default_rng(seed)
        self.obs_dim = 2
        self.act_dim = 1
        self.max_steps = 40
        self.state = None
        self.steps = 0

    def reset(self):
        pos = self.rng.uniform(-1.0, 1.0)
        vel = self.rng.uniform(-0.3, 0.3)
        self.state = np.array([pos, vel], dtype=float)
        self.steps = 0
        return self.state.copy()

    def step(self, action):
        a = float(np.clip(action, -1.0, 1.0))
        pos, vel = self.state
        vel = 0.9 * vel + 0.15 * a
        pos = pos + vel
        self.state = np.array([pos, vel], dtype=float)
        self.steps += 1
        reward = -(pos ** 2 + 0.1 * vel ** 2 + 0.01 * a ** 2)
        done = self.steps >= self.max_steps or abs(pos) > 2.5
        return self.state.copy(), float(reward), bool(done)


# ---------------------------------------------------------------------------
# 数值工具
# ---------------------------------------------------------------------------

def softmax(logits, axis=-1):
    z = logits - np.max(logits, axis=axis, keepdims=True)
    e = np.exp(z)
    return e / np.sum(e, axis=axis, keepdims=True)


def discount_returns(rewards, gamma):
    g = 0.0
    out = np.zeros(len(rewards), dtype=float)
    for t in reversed(range(len(rewards))):
        g = rewards[t] + gamma * g
        out[t] = g
    return out


def epsilon_greedy(q_row, epsilon, rng):
    if rng.random() < epsilon:
        return int(rng.integers(0, len(q_row)))
    return int(np.argmax(q_row))


def one_hot(ids, dim):
    ids = np.atleast_1d(ids).astype(int)
    x = np.zeros((len(ids), dim), dtype=float)
    x[np.arange(len(ids)), ids] = 1.0
    return x


class MLP:
    """两层或三层全连接网络，手写前向与反向。"""

    def __init__(self, sizes, seed=0, out_act="linear"):
        rng = np.random.default_rng(seed)
        self.sizes = sizes
        self.out_act = out_act
        self.W, self.b = [], []
        for i in range(len(sizes) - 1):
            scale = np.sqrt(2.0 / sizes[i])
            self.W.append(rng.normal(0, scale, size=(sizes[i], sizes[i + 1])))
            self.b.append(np.zeros(sizes[i + 1]))

    def copy(self):
        other = MLP(self.sizes, seed=0, out_act=self.out_act)
        other.W = [w.copy() for w in self.W]
        other.b = [b.copy() for b in self.b]
        return other

    def load(self, other):
        self.W = [w.copy() for w in other.W]
        self.b = [b.copy() for b in other.b]

    def forward(self, X):
        X = np.atleast_2d(X).astype(float)
        caches = [X]
        h = X
        for i, (W, b) in enumerate(zip(self.W, self.b)):
            z = h @ W + b
            if i < len(self.W) - 1:
                h = np.maximum(z, 0.0)
            else:
                h = z
            caches.append(h)
        self._caches = caches
        return h

    def backward(self, dout):
        grads_W = [None] * len(self.W)
        grads_b = [None] * len(self.b)
        delta = dout
        for i in reversed(range(len(self.W))):
            h_prev = self._caches[i]
            grads_W[i] = h_prev.T @ delta
            grads_b[i] = delta.sum(axis=0)
            if i > 0:
                delta = (delta @ self.W[i].T) * (self._caches[i] > 0)
        for i in range(len(self.W)):
            grads_W[i] = np.clip(grads_W[i], -5.0, 5.0)
            grads_b[i] = np.clip(grads_b[i], -5.0, 5.0)
        return grads_W, grads_b

    def apply_grads(self, grads_W, grads_b, lr):
        for i in range(len(self.W)):
            self.W[i] -= lr * grads_W[i]
            self.b[i] -= lr * grads_b[i]

    def params(self):
        return self.W + self.b


def moving_average(xs, k=20):
    xs = np.asarray(xs, dtype=float)
    if len(xs) < k:
        return float(xs.mean()) if len(xs) else 0.0
    return float(np.mean(xs[-k:]))
