# nzx-skills

我自己在日常思考、讨论和写长文时反复打磨出来的 **3 个核心 AI Agent Skills**，遵循标准 `SKILL.md` 规范，可直接用于 Cursor、Claude Code、Codex 与 Antigravity。

不堆数量，只收三件彼此咬合的事：**想透 → 聊透 → 写干净**。

---

## 收录的 3 个技能

| 顺序 | 技能目录 | 解决什么问题 | 自带脚本与模板 |
| :--- | :--- | :--- | :--- |
| **01 想透** | [`skills/mental-modeling`](./skills/mental-modeling/SKILL.md) | **领域思维建模与对抗对练**<br>融合毛选《实践论》与现代认知科学（图式降维、结构映射、反例推理、ACT-R 产生式编译）。面对陌生复杂领域，拒绝万字综述灌输，按「本体抽取 → 四维拓扑 → 红队反例 → 两难沙盒 → L1~L5 画布审计」一步步建立直觉网络。 | `scripts/init_domain.py`<br>`references/COGNITIVE_CANVAS.md`<br>`references/MINIMAL_CANVAS.md` |
| **02 聊透** | [`skills/pure-chat-subagent`](./skills/pure-chat-subagent/SKILL.md) | **CLI 空杯纯聊子代理与双模型互改**<br>在终端 CLI 的默认 Work 模式里盘思路或改稿，常被两万多 Token 的工具定义、仓库规则与工程提示词压成 `1-2-3` 汇报腔。该技能在本地剥出一对零工具、零工程规则的纯聊命令（`agychat` + `codexchat`），让 Work 主代理在命令行把它们当“空杯子代理”并行调用，完成盲审挑刺与双模型交叉重写。 | `scripts/setup_pure_chat.py`<br>（支持 `--install` 与 `--verify` 实测 `input_tokens` 降幅） |
| **03 写干净** | [`skills/deslop-writing`](./skills/deslop-writing/SKILL.md) | **中文非虚构去 AI 味五道工序**<br>梳理自 10 篇学术论文与 9 个开源 Humanizer 项目。按「换题检验 → 读者检验 → 骨架检验 → 段落检验 → 句子与词检验」逐层审改公众号、技术文档、需求文档与邮件，在砍掉空话、套路排比和机械加粗的同时，严守事实、数字与确定程度不漂移。 | `scripts/scan_slop.py`<br>（支持 `--before` 改稿前后数字与限定词对账） |

---

## 三者如何串起来用

在终端 Agent（Codex / Antigravity / Claude Code）里写硬核文章或攻克新课题时，三个技能刚好构成一条完整工作流：

```mermaid
flowchart LR
    A["1. 想透：mental-modeling<br>抽 3~5 个硬实体 · 四维连线 · 红队反例"] --> B["2. 聊透：pure-chat-subagent<br>Work 凑齐真材料 · 调空杯子代理推敲互改"]
    B --> C["3. 写干净：deslop-writing<br>五道工序去套话 · scan_slop.py 数字对账"]
```

1. **先立骨架（`mental-modeling`）**：用 `init_domain.py` 建好认知画布，提炼底层不可简化实体，用极端反例和灰度两难沙盒把观点敲实；
2. **再卸外壳深聊（`pure-chat-subagent`）**：由保留完整读写权限的 Work 主代理搜集本地源码、论文或笔记拼成材料包，交给剥掉工程外壳的 `agychat` / `codexchat` 并行盲审或交叉重写，避开主会话的日志噪音与汇报模板；
3. **最后过筛对账（`deslop-writing`）**：按五道工序顺气口，跑 `scan_slop.py <终稿> --before <初稿>` 核对数字、百分比与限定词零误伤后落盘。

---

## 安装方式

### 方式一：通过 `skills` CLI 安装

```bash
npx skills add nlamps99/nzx-skills
```

### 方式二：克隆仓库并软链（推荐，后续 `git pull` 自动同步更新）

```bash
git clone https://github.com/nlamps99/nzx-skills.git ~/code/nzx-skills
cd ~/code/nzx-skills

# 一键软链到本机 Cursor / Claude Code / Codex / Antigravity
python3 scripts/install.py --target all

# 也可只装指定客户端或单个技能
python3 scripts/install.py --target cursor,codex --skill pure-chat-subagent
```

若使用 `pure-chat-subagent`，安装后可运行一次初始化与基准验壳：

```bash
python3 ~/.cursor/skills/pure-chat-subagent/scripts/setup_pure_chat.py --install
python3 ~/.cursor/skills/pure-chat-subagent/scripts/setup_pure_chat.py --verify
```

---

## 目录结构

```text
nzx-skills/
├── skills/
│   ├── mental-modeling/         # 01 领域思维建模与认知脚手架
│   ├── pure-chat-subagent/      # 02 CLI 空杯纯聊子代理与双模型互改
│   └── deslop-writing/          # 03 中文非虚构去 AI 味五道工序
├── scripts/
│   ├── install.py               # 多客户端一键软链/复制安装器
│   └── check_privacy.py         # 隐私路径与密钥自动扫描脚本
└── LICENSE
```

## 相关垂直专题库

- [mental-modeling-skills](https://github.com/nlamps99/mental-modeling-skills)：领域思维建模的六分册展开版仓库
- [product-manager-skills](https://github.com/nlamps99/product-manager-skills)：从 55+ 本经典著作提炼的 33 个产品经理实战技能集

## License

MIT
