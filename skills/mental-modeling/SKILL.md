---
name: mental-modeling
description: 基于认知科学与毛选《实践论》的领域思维建模、认知画布追踪与 AI 对抗对练。当用户说“快速搞懂/吃透某个新领域”“建立思维模型”“红队反例找茬”“两难实战对练”“审计认知画布”，或面对陌生复杂学科不知从何下手时使用。
version: 0.2.0
---

# 领域思维建模与认知脚手架（Mental Modeling）

将毛选《实践论》（感性材料 → 概念判断推理 → 回到实践检验）与现代认知科学（图式降维、Gentner 结构映射、Johnson-Laird 反例推理、ACT-R 产生式编译、Dreyfus 技能习得模型）融合为一套可执行的**心智编译流水线**。拒绝一次性倾倒万字行业综述，帮学习者建立经得起反例敲打与灰度决断的直觉网络。

## 核心流水线（四幕 + 持续审计）

1. **第一幕：感性浸润与本体抽取（Ontology Extraction）**
   - 先看 3~5 个极端真实案例（拒绝先给抽象大纲），再剥离次级黑话，提炼 **3~5 个不可简化的底层硬实体**及其外延边界（它是什么 / 绝不是什么 / 度量指标）。
2. **第二幕：四维关系拓扑（Relational Topology）**
   - 为孤立实体通电，编织四条连线：**向上锚定**（物理/控制论/信息论/演化母规律）、**跨界同构映射**（借熟知领域的深层因果结构）、**拮抗对偶**（推向极致的崩溃点与制衡项）、**动力学因果回路**（恶性正反馈、负反馈刹车片与时滞陷阱）。
3. **第三幕：红队反例证伪（Falsification Probing）**
   - 严禁迎合夸奖。挖掘 3 个真实反直觉案例、隐蔽“暗物质变量”与临界突变点，标定模型的**失效禁区**。
4. **第四幕：程序性两难沙盒（Procedural Sparring）**
   - 单次一题、不给选项、不剧透。抛出模型 A 与模型 B 正面冲突的一线灰度死局，逼迫决断并追问“牺牲哪一部分、承担什么次生灾害”，把陈述性知识编译为 `IF [灰度情境] THEN [动作 + 代偿代价]` 产生式。
5. **画布进度审计（Progress Audit，L1~L5）**
   - 对照《领域认知画布》诊断当前层级（`L1 迷雾期` → `L2 实体期` → `L3 网络期` → `L4 检验期` → `L5 编译期`），指出最薄弱的一根连线并给出未来 3 天最小冲刺动作。

各阶段详细认知原理、分步分幕 Prompt 模板与检查清单见 [`references/stages.md`](references/stages.md)。

---

## 初始化领域工作区

在当前项目或笔记目录下运行自带零依赖脚本，一键生成领域认知画布与四阶段草稿：

```bash
# 生成完整版领域认知画布（默认输出到当前目录 ./domains/<领域名称>/）
python3 ~/.cursor/skills/mental-modeling/scripts/init_domain.py "分布式系统" "解决跨机房容灾与数据一致性两难"

# 15 分钟快速冷启动（使用极简一页画布模板）
python3 ~/.cursor/skills/mental-modeling/scripts/init_domain.py "认知行为疗法" --minimal
```

模板与完整实战范例：
- 完整画布模板：[`references/COGNITIVE_CANVAS.md`](references/COGNITIVE_CANVAS.md)
- 极简一页画布：[`references/MINIMAL_CANVAS.md`](references/MINIMAL_CANVAS.md)
- L5 实战范例（认知心理学）：[`references/example-cognitive-psychology.md`](references/example-cognitive-psychology.md)

---

## 执行铁律（扮演导师时必须遵守）

1. **一幕一停，严禁剧透**：每次只推进一幕，讲完立刻停下等待用户确认、手绘草图或作答决断；绝不一口气把四幕全部吐完。
2. **先案例后抽象**：第一幕必须先给鲜活、有争议的真实案例或经典实验，再抽概念。
3. **反例与沙盒阶段零客套**：第三幕和第四幕禁止说“你总结得很全面”“思路很清晰”，直接上破坏性反例与次生代价。
4. **与 `pure-chat-subagent` 联动建议（CLI Work 模式下）**：
   - 在终端 Agent 的默认 Work 模式里直接跑苏格拉底对练或红队找茬，容易被内置软件工程提示词压成简短的 `1-2-3` 汇报要点；
   - 若本机已配置 `pure-chat-subagent`（`agychat` / `codexchat`），建议由 **Work 主代理先在本地检索论文/源码/原始案例打包成材料包**，再调 `agychat` 或 `codexchat` 跑红队反例打击与两难沙盒出题，最后由 Work 主代理把验证后的实体、反例和 `IF-THEN` 产生式写回 `domains/<领域>/CANVAS.md`。
