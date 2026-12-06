---
name: pure-chat-subagent
description: 在 CLI Work 模式中配置并调度“零工具、零工程规则、零历史”的空杯纯聊子代理（agychat + codexchat），用于思路推敲、大纲打磨、去 AI 味盲审与双模型交叉重写。当用户提到“空杯子代理”“纯聊模式”“agychat”“codexchat”“双模型互改”“剥离 CLI 外壳”或在终端 Agent 里觉得文字干瘪、想切回纯聊天质感时使用。
version: 0.1.0
---

# 空杯纯聊子代理（Work + Pure-Chat Hybrid）

在保留 CLI Work 模式完整工程能力（查仓库、跑脚本、改文件、发草稿）的前提下，通过命令行把重度思考与文字打磨外包给**剥离了工具 Schema、MCP、插件、仓库规则和软件工程系统提示词**的独立纯聊进程（`agychat` 与 `codexchat`）。

## 为什么不用内置 Subagent？

CLI 工具内置的子代理（如 `agy` 的 `self` 或常规 `Task` 子代理）只隔离**对话历史**，仍然默认站在当前代码仓库里启动，完整继承：

1. 软件工程导向的内置系统提示词（如要求 `concise, direct, and to the point`、优先给可执行要点）；
2. 仓库级与全局规则文件（`AGENTS.md`、`CLAUDE.md`、`.cursor/rules`）；
3. 二十多个文件读写、终端执行、桌面/浏览器控制工具与 MCP 的 JSON Schema；
4. 常驻插件与本地 Skills 列表。

实测同一句“回复两个字：正常”（固定 `low` 推理档），默认 Work 模式单轮 `input_tokens` 常在 20,000 以上；切成独立空目录 + 零工具 + 纯对话提示词的空杯进程后，单轮 `input_tokens` 可压到约 600（砍掉 97% 以上的背景工程噪音），讨论立意、拆解模糊问题和改写中文长文时不再动辄滑向 `1-2-3` 汇报腔。

---

## 一键安装与验壳

首次在新机器上使用，或怀疑终端又攒了新插件/垫片时，运行自带脚本：

```bash
# 预览将生成的配置（不改本地文件）
python3 ~/.cursor/skills/pure-chat-subagent/scripts/setup_pure_chat.py --dry-run

# 安装 ~/.local/bin/agychat 与 ~/.local/bin/codexchat（不触碰日常 ~/.codex 主配置）
python3 ~/.cursor/skills/pure-chat-subagent/scripts/setup_pure_chat.py --install

# 跑单轮 input_tokens 对照基准，验证工程外壳是否卸干净
python3 ~/.cursor/skills/pure-chat-subagent/scripts/setup_pure_chat.py --verify
```

> 如果本机从仓库目录引用该 Skill，将路径替换为对应目录（如 `.cursor/skills/pure-chat-subagent/scripts/setup_pure_chat.py`）。`--install` 只从用户现有的 `~/.codex/config.toml` 动态继承模型与 Provider 路由并软链 `auth.json`，不会硬编码任何密钥，也不会改动日常写代码用的 `~/.codex/`。

安装完成后确保 `~/.local/bin` 在 `PATH` 中，即可在任意目录直接使用：

- `agychat`：切入 `~/.agy-empty` 空目录并加载零工具 `chat` Agent（底层通常选 Claude Opus / Sonnet）
- `codexchat`：过滤终端注入垫片（如 `cmux-cli-shims`），挂载独立 `~/.codex-chat` 配置并切入空目录运行（底层通常选 GPT 系列）

---

## Work 主代理的三种标准调度模式

人始终留在 Work 模式主窗口里，按任务阶段把纯文本数据包交给空杯进程：

### 模式 1：单轮深想与盘大纲（Brainstorm）

适用：选题发散、架构权衡、论文/长文立意推敲。

1. **Work 主代理凑齐真材料**：先在仓库里检索源码、实验记录、原书摘录或已有笔记，整理成一份干净的临时输入文件（如 `/tmp/think_packet.txt`），绝不裸丢一句空泛题目。
2. **调空杯进程推敲**：
   ```bash
   ~/.local/bin/agychat --disable-slash-commands -p "$(cat /tmp/think_packet.txt)" > /tmp/ideas_claude.md
   ~/.local/bin/codexchat exec --ephemeral -o /tmp/ideas_gpt.md - < /tmp/think_packet.txt
   ```
3. **Work 主代理收敛落盘**：对比两边思路，结合本地代码/资料定下结构。

### 模式 2：双模型独立盲审（Blind Critique）

适用：初稿写完后挑逻辑漏洞、查证据越界、去 AI 味。

1. 把「目标初稿 + 核查标准（如 `deslop-writing` 规范或审稿清单）+ 硬性事实边界」拼进 `/tmp/review_packet.txt`。
2. 并行启动 `agychat` 与 `codexchat` 独立盲审（互不看对方意见）：
   ```bash
   ~/.local/bin/agychat --disable-slash-commands -p "$(cat /tmp/review_packet.txt)" > /tmp/critique_claude.md &
   P1=$!
   ~/.local/bin/codexchat exec --ephemeral -o /tmp/critique_gpt.md - < /tmp/review_packet.txt &
   P2=$!
   wait $P1 $P2
   ```
3. **共识优先 + 本地核查**：两边同时指出的硬伤（如口径混杂、过度推断、套话升华）优先改；涉及本地代码、命令参数或文献原文的疑点，**必须由 Work 主代理回本地文件核实**，不能盲信空杯模型的记忆。

### 模式 3：双模型交叉互改重写（Cross-Polish & Synthesis）

适用：重要长文、核心文档的终稿打磨。

1. **第一轮（并行独立重写）**：给 `agychat` 和 `codexchat` 同一份「原稿 + 事实账本（不可改歪的数字、路径、格式约束）+ 作者文风参考」，各自产出一版完整改稿 `round1_claude.md` 与 `round1_gpt.md`。
2. **第二轮（交叉互审与融合）**：把两版改稿连同事实账本一起喂回纯聊进程：
   - 让一方挑出两版各自的优缺点、遗漏细节或脚本/参数出入；
   - 取结构与气口最稳的一版做底稿，吸收另一版更准的拆解与过渡句，合成终稿。
3. **第三轮（Work 主代理守门校验）**：
   - 将终稿写回仓库文件；
   - 如安装了 `deslop-writing`，运行 `scan_slop.py <终稿> --before <初稿>` 校验数字、百分比、限定词有无漂移；
   - 涉及前端/公众号排版时，在本地跑渲染预览确认最终视觉效果。

---

## 能力边界（什么时候不要卸壳）

1. **跨文件事实检索与代码修改必须留在 Work 模式**：追源码调用链、核对本地文献库原话、修改多处接口定义时，拿掉读取与搜索工具只会逼模型凭记忆硬猜。
2. **先凑材料再卸壳**：空杯模式解决的是“工程提示词与工具噪音把文风推向汇报腔”，解决不了“没有事实输入”。顺序永远是：**Work 模式搜集真材料 -> 空杯子代理推敲/互改 -> Work 模式核实并落盘**。
3. **推理档位按需控制**：`codexchat` 在 `max` 推理档处理万字长提示词可能耗时 5–10 分钟；日常审稿与重写建议传 `-c model_reasoning_effort='"high"'`，兼顾深度与响应速度。
