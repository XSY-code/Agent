# 第 6 课：时序差分、SARSA 与 Q-learning

## 本课目标

- 理解 TD：走一步就用「即时奖励 + 下一状态估计」更新当前估计。
- 写出 SARSA、期望 SARSA、Q-learning 的更新公式，并分清同策略与异策略。
- 知道 n 步回报和资格迹如何在蒙特卡洛与单步 TD 之间折中。

## 知识点分层

| 深度 | 内容 |
| --- | --- |
| 必须掌握 | TD(0)；SARSA；Q-learning；悬崖行走上两者的行为差别 |
| 建议掌握 | 期望 SARSA；n 步 TD；TD(\(\lambda\)) 与资格迹直觉 |
| 了解即可 | 收敛证明细节、Double Q-learning 的表格版推导 |

## 6.1 通俗解释

蒙特卡洛要等整局结束，才知道刚才那步到底好不好。时序差分更像边走边改：

> 我原来以为这步值 3 分。实际走完这一步，拿到 1 分，并且新局面看起来值 4 分。那么这步现在应该更接近 \(1 + 0.9 \times 4 = 4.6\)。

这里的「新局面看起来值多少」来自当前估计，所以 TD 是**自举**：用估计更新估计。它的好处是每一步都能学，不必等终点；代价是早期估计不准时，目标也会跟着不准。

SARSA 和 Q-learning 都是在学 \(Q\)，差别只在「下一状态的价值怎么取」：

- SARSA 看自己下一步**实际会做**的动作。训练时如果还在随机探索，它会把「探索时可能踩坑」算进去。
- Q-learning 看下一状态**最好**的那个动作。它瞄准的是贪婪最优策略，哪怕当前行为还在探索。

## 6.2 TD(0) 预测

学 \(V^\pi\) 时，单步 TD 目标是 \(r_{t+1} + \gamma V(S_{t+1})\)：

\[
V(S_t) \leftarrow V(S_t) + \alpha \big[r_{t+1} + \gamma V(S_{t+1}) - V(S_t)\big]
\]

括号里叫 **TD 误差**，常记为 \(\delta_t\)。若回合结束，\(V(S_{t+1})\) 取 0。

对比三种目标：

| 方法 | 更新目标 | 要不要等回合结束 | 自举 |
| --- | --- | --- | --- |
| 蒙特卡洛 | \(G_t\) | 要 | 否 |
| TD(0) | \(r_{t+1} + \gamma V(S_{t+1})\) | 不要 | 是 |
| 动态规划 | \(\sum p [r + \gamma V(s')]\) | 不要，但要模型 | 是 |

## 6.3 SARSA：同策略 TD 控制

名字来自一次更新用到的五个量：\(S, A, R, S', A'\)。

\[
Q(S, A) \leftarrow Q(S, A) + \alpha \big[R + \gamma Q(S', A') - Q(S, A)\big]
\]

\(A'\) 必须是当前策略在 \(S'\) 真正选出的动作。若当前策略是 \(\varepsilon\)-greedy，更新就会反映这个带探索的策略。

**期望 SARSA** 不采样 \(A'\)，而是按策略概率把下一状态所有动作平均：

\[
Q(S, A) \leftarrow Q(S, A) + \alpha \Big[R + \gamma \sum_{a'} \pi(a' \mid S') Q(S', a') - Q(S, A)\Big]
\]

它仍然是同策略的，但少了「下一步碰巧抽到哪个动作」的方差。

## 6.4 Q-learning：异策略 TD 控制

\[
Q(S, A) \leftarrow Q(S, A) + \alpha \big[R + \gamma \max_{a'} Q(S', a') - Q(S, A)\big]
\]

行为策略可以是 \(\varepsilon\)-greedy，更新目标却使用 \(\max Q\)。因此它学的是最优动作价值 \(Q^\star\)，属于**异策略**。

终止时没有 \(\max\) 项：

```python
target = reward if done else reward + gamma * np.max(Q[s_next])
Q[s, a] += alpha * (target - Q[s, a])
```

## 6.5 悬崖行走：为什么两条路会分开

经典悬崖行走是 4×12 格子：

- 起点左下，终点右下。
- 底边中间是悬崖，掉下去 \(-100\)，并回到起点。
- 每走一步 \(-1\)。

最优贪婪路径贴着悬崖走，最短。可训练时若还有 \(\varepsilon\) 探索，贴悬崖一旦随机走错就会掉下去。

- SARSA 更新时考虑自己还会探索，于是把贴悬崖的动作估得更危险，学到的是更靠上的安全路。训练平均回报往往更高。
- Q-learning 更新时假设下一步会选最优动作，于是学到贴悬崖的短路。训练时因为探索仍可能掉崖，平均回报可能更低；把探索关掉后，贪婪路径更短。

所以比较算法时，必须说清楚：你比的是训练回报，还是贪婪评估回报。

## 6.6 n 步回报与资格迹

单步 TD 看得近，蒙特卡洛看得远。n 步回报夹在中间：

\[
G_{t:t+n} = r_{t+1} + \gamma r_{t+2} + \cdots + \gamma^{n-1} r_{t+n} + \gamma^n V(S_{t+n})
\]

\[
V(S_t) \leftarrow V(S_t) + \alpha \big[G_{t:t+n} - V(S_t)\big]
\]

\(n=1\) 就是 TD(0)，\(n \to \infty\) 就是蒙特卡洛。

TD(\(\lambda\)) 把不同 n 步回报按 \(\lambda\) 加权平均。实现上常用**资格迹**：最近访问过的状态留下痕迹，后面出现 TD 误差时，这些状态一起更新。\(\lambda = 0\) 回到单步 TD，\(\lambda = 1\) 接近蒙特卡洛。入门先掌握「它在折中远近目标」即可。

## 6.7 怎么实现

见 `scripts/06_td_sarsa_q.py`。同一套悬崖环境、同样的 \(\alpha, \gamma, \varepsilon\)，分别跑 SARSA 和 Q-learning。

SARSA 必须先选出 \(A'\)，再用 \(Q(S', A')\)：

```python
na = epsilon_greedy(Q[ns], epsilon, rng)
target = r if done else r + gamma * Q[ns, na]
Q[s, a] += alpha * (target - Q[s, a])
s, a = ns, na
```

Q-learning 每步重新选动作，目标用最大 Q：

```python
a = epsilon_greedy(Q[s], epsilon, rng)
ns, r, done = env.step(a)
target = r if done else r + gamma * np.max(Q[ns])
```

跑完后对照三件事：后 50 局训练平均回报、贪婪路径长度、贪婪路径回报。通常 SARSA 训练回报更高，Q-learning 贪婪路径更短。

## 小结

- TD 用 \(r + \gamma V(s')\) 当目标，走一步就能更新。
- SARSA 用实际下一步动作，是同策略；Q-learning 用最大 Q，是异策略。
- 悬崖行走上，SARSA 更考虑探索风险，Q-learning 更贴近最优贪婪路径。
- n 步方法和资格迹在「看得近」和「看得远」之间折中。

## 小练习

1. 写出 Q-learning 的一步更新，并指出哪一项体现了「最优」。
2. SARSA 的 \(A'\) 为什么不能改成 \(\arg\max Q(S', \cdot)\)？改了之后它还是 SARSA 吗？
3. 若 \(\varepsilon = 0\)，SARSA 和 Q-learning 的更新还有差别吗？
4. 跑 `python scripts/06_td_sarsa_q.py`，记录两条贪婪路径的长度。
