# 第 10 课：Actor-Critic 与优势估计

## 本课目标

- 把策略网络和价值网络组合起来：演员负责选动作，评论家负责打分。
- 理解优势函数 \(A(s, a) = Q(s, a) - V(s)\) 为什么适合当策略梯度的权重。
- 掌握 TD 误差、n 步优势和 GAE。

## 知识点分层

| 深度 | 内容 |
| --- | --- |
| 必须掌握 | Actor-Critic 分工；优势函数；用 TD 误差更新演员和评论家 |
| 建议掌握 | n 步优势；GAE(\(\gamma, \lambda\))；A2C 的同步直觉 |
| 了解即可 | A3C 异步细节、兼容函数近似条件的完整证明 |

## 10.1 通俗解释

REINFORCE 用整局回报给动作打分，准，但抖，而且要等结束。评论家的办法是：另外训练一个价值函数，专门预测「按当前策略，这个状态大概能拿多少」。

于是一步之后就可以说：

- 评论家原来以为这里值 10 分。
- 实际拿到 1 分，新状态看起来值 12 分，折扣后大约是 11.8。
- 比预期好了 1.8 分。这个差额就是给演员的信号：刚才那个动作值得加强。

演员不再问「这局最终得了多少」，而是问「这一步比平时好还是差」。这就是优势。

## 10.2 优势函数

\[
A^\pi(s, a) = Q^\pi(s, a) - V^\pi(s)
\]

它表示：在状态 \(s\) 做动作 \(a\)，比「按策略随便做」好多少。

- \(A > 0\)：这个动作优于平均，应提高概率。
- \(A < 0\)：这个动作差于平均，应降低概率。
- 同一状态下，所有动作的优势按策略加权平均为 0。

策略梯度可以写成：

\[
\nabla_\theta J(\theta) = \mathbb{E}\big[A^\pi(S, A) \nabla_\theta \log \pi_\theta(A \mid S)\big]
\]

用优势代替 \(Q\) 或 \(G_t\)，是因为减去 \(V(s)\) 这个基线后，方差通常更小。

## 10.3 一步 Actor-Critic

评论家用 TD 学习 \(V_\phi\)：

\[
\delta_t = r_{t+1} + \gamma V_\phi(s_{t+1}) - V_\phi(s_t)
\]

\[
\phi \leftarrow \phi + \alpha_\phi \delta_t \nabla_\phi V_\phi(s_t)
\]

\(\delta_t\) 本身就是优势的一步估计：如果动作带来的结果好于当前 \(V(s)\)，\(\delta_t\) 为正。演员于是：

\[
\theta \leftarrow \theta + \alpha_\theta \delta_t \nabla_\theta \log \pi_\theta(a_t \mid s_t)
\]

这就是最基本的 Actor-Critic。它每步都能更新，不必等回合结束。

## 10.4 n 步优势与 GAE

一步 TD 偏差较大，蒙特卡洛优势方差较大。n 步优势折中：

\[
\hat{A}_t^{(n)} = r_{t+1} + \gamma r_{t+2} + \cdots + \gamma^{n-1} r_{t+n} + \gamma^n V(s_{t+n}) - V(s_t)
\]

**GAE**（Generalized Advantage Estimation）把不同 n 步优势按 \(\lambda\) 加权：

\[
\hat{A}_t^{\text{GAE}(\gamma, \lambda)} = \sum_{l=0}^{\infty} (\gamma \lambda)^l \delta_{t+l}
\]

其中 \(\delta_t = r_{t+1} + \gamma V(s_{t+1}) - V(s_t)\)。

- \(\lambda = 0\)：只用一步 TD 误差，偏差大、方差小。
- \(\lambda = 1\)：变成蒙特卡洛优势，偏差小、方差大。
- 实践中常取 \(\lambda = 0.95\) 左右。

实现时从后往前递推最方便：

```python
last = 0
for t in reversed(range(T)):
    delta = rewards[t] + gamma * V[t+1] - V[t]
    last = delta + gamma * lam * last
    adv[t] = last
returns[t] = adv[t] + V[t]
```

评论家去拟合 `returns`，演员用 `adv` 当权重。PPO 的常见实现也是这套 GAE。

## 10.5 A2C 与 A3C 放在哪一层理解

- **A2C**：多个环境同步采样，凑成一批后再更新。梯度更稳，实现也更直接。
- **A3C**：多个工人异步更新同一套参数。它解决的是并行采样，不改变 Actor-Critic 的目标。

本课脚本是单环境版本，重点看「演员 + 评论家 + GAE」怎样一起工作。

## 10.6 怎么实现

见 `scripts/10_actor_critic.py`。环境仍是 CartPole。每一局：

1. 演员按 \(\pi_\theta\) 采样动作，评论家记录 \(V(s)\)。
2. 局结束后用 GAE 计算优势和回报。
3. 评论家最小化 \(V(s)\) 与回报的均方误差。
4. 演员按优势做策略梯度上升。

演员更新的核心与第 9 课相同，只是权重从标准化回报换成了优势：

```python
dout = softmax(logits)
dout[np.arange(len(A)), A] -= 1.0
dout *= adv.reshape(-1, 1) / len(A)
```

训练后，贪婪评估步数应明显高于开局。Actor-Critic 通常比原始 REINFORCE 更早获得可用策略，但评论家若估得很差，演员也会被带偏。所以要同时看回报是否上升，以及价值损失有没有在合理范围。

## 小结

- Actor-Critic 用评论家估价值，用演员改策略。
- 优势 \(A = Q - V\) 表示动作比平均水平好多少。
- TD 误差是一步优势估计；GAE 用 \(\lambda\) 在偏差和方差之间折中。
- 评论家拟合回报，演员用优势加权 \(\nabla \log \pi\)。

## 小练习

1. 为什么策略梯度里用 \(A(s, a)\) 通常比直接用 \(G_t\) 更稳？
2. 写出一步 TD 误差 \(\delta_t\)，并说明它怎样同时服务评论家和演员。
3. GAE 中 \(\lambda = 0\) 和 \(\lambda = 1\) 分别退化成什么？
4. 跑 `python scripts/10_actor_critic.py`，记录贪婪评估的平均步数。
