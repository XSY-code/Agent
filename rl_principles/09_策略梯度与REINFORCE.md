# 第 9 课：策略梯度与 REINFORCE

## 本课目标

- 理解另一条路：不先学 Q，直接调策略参数，让期望回报上升。
- 掌握策略梯度定理的可用形式，以及 REINFORCE 如何用一局回报估计它。
- 知道基线为什么能减方差，以及策略方法适合什么问题。

## 知识点分层

| 深度 | 内容 |
| --- | --- |
| 必须掌握 | 目标 \(J(\theta)\)；\(\nabla \log \pi\)；REINFORCE；回报高则提高该动作概率 |
| 建议掌握 | 基线；奖励到未来（reward-to-go）；策略方法与价值方法的分工 |
| 了解即可 | 策略梯度定理的完整证明、自然梯度 |

## 9.1 通俗解释

价值方法像先给每个动作打分，再选最高分。策略方法像直接培养习惯：

- 某个状态下做了某个动作，后来结果很好，就让以后更常这样做。
- 结果不好，就让以后少这样做。

它不要求动作必须能列出一张 Q 表。动作连续时，对每个动作求 \(\max Q\) 很别扭，直接输出动作或动作分布往往更自然。随机策略也很好表示：网络输出概率即可。

REINFORCE 是最朴素的策略梯度：等一局结束，用真实回报当「这次好不好」的分数。分数高，就提高这一局里实际做过的那些动作的概率。

## 9.2 目标函数

设策略为 \(\pi_\theta(a \mid s)\)。一局轨迹 \(\tau = (s_0, a_0, r_1, \ldots)\) 的概率同时取决于策略和环境。目标是期望回报：

\[
J(\theta) = \mathbb{E}_{\tau \sim \pi_\theta}[G(\tau)]
\]

训练做梯度上升：\(\theta \leftarrow \theta + \beta \nabla_\theta J(\theta)\)。

## 9.3 数学推理：策略梯度定理

轨迹概率里，环境转移不依赖 \(\theta\)，依赖 \(\theta\) 的是每一步的 \(\pi_\theta(a_t \mid s_t)\)。对 \(\log\) 概率求导后，可以得到：

\[
\nabla_\theta J(\theta) = \mathbb{E}_{\pi_\theta}\Big[\sum_t G_t \nabla_\theta \log \pi_\theta(A_t \mid S_t)\Big]
\]

更常见的写法是用动作价值：

\[
\nabla_\theta J(\theta) = \mathbb{E}\big[Q^{\pi}(S, A) \nabla_\theta \log \pi_\theta(A \mid S)\big]
\]

直觉：

- \(\nabla_\theta \log \pi_\theta(A \mid S)\) 指向「让这个动作更可能出现」的参数方向。
- 前面乘上 \(Q\) 或 \(G_t\)，表示这个方向要按结果好坏加权。结果好，就朝这个方向走；结果差，就反方向走。

REINFORCE 用一局里实际算出的 \(G_t\) 代替 \(Q\)：

\[
\theta \leftarrow \theta + \beta \sum_t G_t \nabla_\theta \log \pi_\theta(A_t \mid S_t)
\]

因为时刻 \(t\) 的动作影响不到它之前的奖励，把 \(G_t\) 换成「从 t 往后的回报」仍然正确，而且方差更小。这叫 reward-to-go。

## 9.4 基线

\(G_t\) 本身波动大。减去一个不依赖当前动作的基线 \(b(S_t)\)，期望梯度不变：

\[
\nabla_\theta J(\theta) = \mathbb{E}\big[(G_t - b(S_t)) \nabla_\theta \log \pi_\theta(A_t \mid S_t)\big]
\]

原因是：

\[
\sum_a \pi(a \mid s) \nabla_\theta \log \pi(a \mid s) = \nabla_\theta \sum_a \pi(a \mid s) = \nabla_\theta 1 = 0
\]

所以 \(\mathbb{E}[b(s) \nabla \log \pi] = 0\)。最常用的基线是 \(V(s)\)，这时 \(G_t - V(s)\) 就是优势的蒙特卡洛估计。第 10 课会专门讲评论家。

本课脚本先用更简单的办法：把一局里的 \(G_t\) 标准化，相当于减去均值再缩放，训练会稳一些。

## 9.5 离散策略的实现细节

策略网络输出 logits，softmax 得到概率。对实际采取的动作 \(a\)，

\[
\frac{\partial \log \pi(a \mid s)}{\partial z_k} = \mathbf{1}[k = a] - \pi(k \mid s)
\]

因此，若要对 \(J\) 做上升，等价于对 logits 做：与 \((\text{onehot}(a) - \pi)\) 成正比、再乘上优势的更新。脚本里用梯度下降接口时，把 `dout` 设成 \((\pi - \text{onehot}(a)) \times G_t\)。

## 9.6 怎么实现

见 `scripts/09_reinforce.py`。环境是 CartPole：推车要让杆尽量久地立住，每立住一步奖励 \(+1\)，最多 200 步。

一局结束后：

```python
G = discount_returns(rewards, gamma)
G = (G - G.mean()) / (G.std() + 1e-6)
# 对每一步：提高该动作概率，权重为 G[t]
```

训练时按概率采样动作；评估时选概率最大的动作。随机策略大约只能撑十几到三十步。训练后，贪婪评估应能明显接近 200 步。

实现时注意：

1. 必须用 \(\log \pi(a \mid s)\) 对**实际采样到的动作**求导，不能对最大概率动作求导。
2. 一局越长，后面步骤的 \(G_t\) 越小，这正是折扣回报在分配功劳。
3. REINFORCE 方差大，曲线会抖。看滑动平均和最终贪婪评估，不要只看单局。

## 9.7 策略梯度的边界

- 它直接优化策略，适合连续动作和随机策略。
- 原始 REINFORCE 必须等回合结束，样本效率通常不如 Actor-Critic。
- 它是同策略方法：数据必须来自当前 \(\pi_\theta\)。策略一更新，旧数据原则上就不能原样再用。第 11 课的 PPO 会用比率和裁剪，小心地复用刚采集的一批数据。

## 小结

- 策略梯度直接提高高回报动作的概率。
- 可用梯度与 \(G_t \nabla \log \pi(a_t \mid s_t)\) 成正比。
- 基线不改变期望梯度，但能减方差。
- REINFORCE 用完整回报，简单，但方差大、必须等回合结束。

## 小练习

1. 用自己的话解释：为什么更新里会出现 \(\nabla \log \pi\)，而不是 \(\nabla \pi\)。
2. 基线为什么必须不依赖当前动作？
3. 写出 reward-to-go 版本的 REINFORCE 更新。
4. 跑 `python scripts/09_reinforce.py`，比较训练前后杆立住的平均步数。
